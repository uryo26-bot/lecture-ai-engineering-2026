# lambda/index.py
import json
import os
import boto3
import re  # 正規表現モジュールをインポート
from botocore.exceptions import ClientError

# GeminiへのHTTP通信に使用するライブラリ
import urllib.error
import urllib.parse #モデル名をURL用に変換する（エンコード）
import urllib.request #GeminiへPOSTする

gemini_api_key = None #グローバル変数を用意

# Lambda コンテキストからリージョンを抽出する関数
def extract_region_from_arn(arn):
    # ARN 形式: arn:aws:lambda:region:account-id:function:function-name
    match = re.search('arn:aws:lambda:([^:]+):', arn)
    if match:
        return match.group(1)
    return "us-east-1"  # デフォルト値

# グローバル変数としてクライアントを初期化（初期値）
bedrock_client = None

# 今後のモデル変更を容易にするために、モデルプロバイダーとモデルIDを環境変数から取得するようにする
MODEL_PROVIDER = os.environ.get("MODEL_PROVIDER", "bedrock").strip().lower()
# モデルID
MODEL_ID = os.environ.get("MODEL_ID", "us.amazon.nova-lite-v1:0")

# 1 回のリクエストで受け付ける量の上限（Bedrock の料金が増えすぎないようにする）
MAX_MESSAGE_CHARS = 4000     # 1 つのメッセージの文字数
MAX_HISTORY_MESSAGES = 20    # モデルに送る会話の履歴の数（古いものから捨てる）

# 画面に返す HTTP ヘッダー（CORS）
RESPONSE_HEADERS = {
    "Content-Type": "application/json",
    "Access-Control-Allow-Origin": "*",
    "Access-Control-Allow-Headers": "Content-Type,X-Amz-Date,Authorization,X-Api-Key,X-Amz-Security-Token",
    "Access-Control-Allow-Methods": "OPTIONS,POST"
}


# リクエストの内容に誤りがあるときに使う例外（400 を返す）
class BadRequest(Exception):
    pass


def make_response(status_code, body):
    return {
        "statusCode": status_code,
        "headers": RESPONSE_HEADERS,
        "body": json.dumps(body)
    }

def get_gemini_api_key():
    global gemini_api_key

    if gemini_api_key is None:
        secret_arn = os.environ.get("GEMINI_API_KEY_SECRET_ARN")
        if not secret_arn:
            raise RuntimeError("GEMINI_API_KEY_SECRET_ARN is not configured")

        secretsmanager = boto3.client("secretsmanager")
        secret = secretsmanager.get_secret_value(SecretId=secret_arn)
        gemini_api_key = secret["SecretString"]

    return gemini_api_key


# リクエストボディを確かめ、メッセージと会話履歴を取り出す
def parse_request(event):
    try:
        body = json.loads(event.get('body') or '')
    except json.JSONDecodeError:
        raise BadRequest("request body must be JSON")
    if not isinstance(body, dict):
        raise BadRequest("request body must be a JSON object")

    message = body.get('message')
    if not isinstance(message, str) or not message.strip():
        raise BadRequest("message must be a non-empty string")
    if len(message) > MAX_MESSAGE_CHARS:
        raise BadRequest(f"message must be at most {MAX_MESSAGE_CHARS} characters")

    conversation_history = body.get('conversationHistory', [])
    if not isinstance(conversation_history, list):
        raise BadRequest("conversationHistory must be a list")
    for msg in conversation_history:
        if (not isinstance(msg, dict)
                or msg.get("role") not in ("user", "assistant")
                or not isinstance(msg.get("content"), str)
                or len(msg["content"]) > MAX_MESSAGE_CHARS):
            raise BadRequest("conversationHistory has an invalid message")

    # 新しいほうから MAX_HISTORY_MESSAGES 件だけ使う。
    # 会話はユーザーの発言から始める必要があるので、先頭の assistant は捨てる
    history = conversation_history[-MAX_HISTORY_MESSAGES:]
    while history and history[0]["role"] != "user":
        history = history[1:]

    return message, history

#履歴をBedrock用のメッセージ形式に変換する関数
def build_bedrock_messages(messages):
    bedrock_messages = []
    for msg in messages:
        bedrock_messages.append({
            "role": msg["role"],
            "content": [{"text": msg["content"]}]
        })
    return bedrock_messages

#履歴をGemini用のメッセージ形式に変換する関数
def build_gemini_contents(messages):
    gemini_contents = []
    for msg in messages:
        gemini_contents.append({
            "role": "model" if msg["role"] == "assistant" else "user", #Geminiではuser, modelどちらかのroleを使う
            "parts": [{"text": msg["content"]}]
        })
    return gemini_contents

# Bedrockをを呼び出す関数
def invoke_bedrock(messages, region):
    global bedrock_client

    if bedrock_client is None:
        bedrock_client = boto3.client(
            "bedrock-runtime",
            region_name=region
        )
        print(f"Initialized Bedrock client in region: {region}")

    request_payload = {
        "messages": build_bedrock_messages(messages),
        "inferenceConfig": {
            "maxTokens": 512,
            "stopSequences": [],
            "temperature": 0.7,
            "topP": 0.9
        }
    }

    print(
        "Calling Bedrock invoke_model API with payload:",
        json.dumps(request_payload, ensure_ascii=False)
    )

    response = bedrock_client.invoke_model(
        modelId=MODEL_ID,
        body=json.dumps(request_payload),
        contentType="application/json"
    )
    response_body = json.loads(response["body"].read())

    print(
        "Bedrock response:",
        json.dumps(response_body, ensure_ascii=False)
    )

    try:
        return response_body[
            "output"
        ]["message"]["content"][0]["text"]
    except (KeyError, IndexError, TypeError) as error:
        raise RuntimeError(
            "Bedrock response did not contain text"
        ) from error

# Geminiを呼び出す関数
def invoke_gemini(messages):
    request_payload = {
        "contents": build_gemini_contents(messages),
        "generationConfig": {
            "maxOutputTokens": 512,
            "stopSequences": [],
            "temperature": 0.7,
            "topP": 0.9
        }
    }

    model_name = urllib.parse.quote(MODEL_ID, safe="-._")
    url = (
        "https://generativelanguage.googleapis.com/v1beta/models/"
        f"{model_name}:generateContent"
    )

    request = urllib.request.Request(
        url,
        data=json.dumps(
            request_payload,
            ensure_ascii=False
        ).encode("utf-8"),
        headers={
            "Content-Type": "application/json",
            "x-goog-api-key": get_gemini_api_key()
        },
        method="POST"
    )

    with urllib.request.urlopen(request, timeout=25) as response:
        response_body = json.loads(
            response.read().decode("utf-8")
        )

    try:
        assistant_response = (
            response_body["candidates"][0]
            ["content"]["parts"][0]["text"]
        )
    except (KeyError, IndexError, TypeError) as error:
        raise RuntimeError(
            "Gemini response did not contain text"
        ) from error

    usage = response_body.get("usageMetadata", {})
    print("Gemini token usage:", json.dumps({
        "promptTokenCount": usage.get("promptTokenCount"),
        "candidatesTokenCount": usage.get("candidatesTokenCount"),
        "totalTokenCount": usage.get("totalTokenCount")
    }))

    return assistant_response





# プロバイダー切り替え時に使用する関数
def invoke_model(messages, region):
    if MODEL_PROVIDER == "bedrock":
        return invoke_bedrock(messages, region)

    if MODEL_PROVIDER == "gemini":
        return invoke_gemini(messages)

    raise RuntimeError(
        f"Unsupported MODEL_PROVIDER: {MODEL_PROVIDER}"
    )

# Lambda呼び出し関数
def lambda_handler(event, context):
    try:# リクエストボディの解析
        message, conversation_history = parse_request(event)
        region = extract_region_from_arn(
            context.invoked_function_arn
        )

        # 会話履歴を使用
        messages = conversation_history.copy()
        # ユーザーメッセージを追加
        messages.append({
                    "role": "user",
                    "content": message
                })
        print("Processing message:", message)
        print("Using provider:", MODEL_PROVIDER)
        print("Using model:", MODEL_ID)

        assistant_response = invoke_model(messages, region)

        messages.append({
            "role": "assistant",
            "content": assistant_response
        })

        return make_response(200, {
            "success": True,
            "response": assistant_response,
            "conversationHistory": messages
        })

    except BadRequest as error:
        print("Bad request:", str(error))
        return make_response(400, {
            "success": False,
            "error": str(error)
        })
    
    except Exception as error:
        print("Error:", str(error))
        return make_response(500, {
            "success": False,
            "error": "Internal server error"
        })
