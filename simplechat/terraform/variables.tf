variable "aws_region" {
  description = "デプロイ先の AWS リージョン"
  type        = string
  default     = "us-east-1"
}

variable "allowed_account_ids" {
  description = "適用を許可する AWS アカウント ID のリスト。null の場合は制限しない"
  type        = list(string)
  default     = null
}

variable "allowed_emails" {
  description = "ログインできるユーザーのメールアドレスのリスト。ここにないアドレスではサインアップもログインもできない"
  type        = list(string)

  validation {
    condition     = length(var.allowed_emails) > 0
    error_message = "allowed_emails に、ログインに使うメールアドレスを 1 つ以上書いてください。"
  }

  validation {
    condition     = alltrue([for e in var.allowed_emails : can(regex("^[^@\\s]+@[^@\\s]+\\.[^@\\s]+$", e))])
    error_message = "allowed_emails には、メールアドレスの形（例：name@example.ac.jp）で書いてください。"
  }

  validation {
    condition     = alltrue([for e in var.allowed_emails : !endswith(lower(e), "@example.com")])
    error_message = "allowed_emails が例のまま（@example.com）です。自分のメールアドレスに書き換えてください。"
  }

  validation {
    condition     = length(distinct([for e in var.allowed_emails : lower(e)])) == length(var.allowed_emails)
    error_message = "allowed_emails に同じメールアドレスが重複しています。"
  }
}

variable "project_name" {
  description = "リソース名の接頭辞とタグに使うプロジェクト名（英小文字・数字・ハイフン）"
  type        = string
  default     = "simplechat"

  validation {
    condition     = can(regex("^[a-z0-9-]{3,20}$", var.project_name))
    error_message = "project_name は英小文字・数字・ハイフンで 3〜20 文字にしてください。"
  }
}

variable "model_id" {
  description = "選択中のプロバイダーで使用するモデルID（Bedrockの場合は Bedrock のモデルID、Geminiの場合は Geminiのモデル名）"
  type        = string
  default     = "us.amazon.nova-lite-v1:0"
}

variable "model_provider" {
  description = "Lambdaから呼び出すLLMプロバイダー"
  type        = string
  default     = "bedrock"

  validation {
    condition     = contains(["bedrock", "gemini"], var.model_provider)
    error_message = "model_provider は bedrock または gemini を指定してください"
  }
}

variable "gemini_secret_name" {
  description = "Gemini APIキーを保存したSecrets Managerシークレット名"
  type        = string
  default     = "simplechat/gemini-api-key"
}

variable "lambda_timeout_seconds" {
  description = "チャット用 Lambda のタイムアウト（秒）"
  type        = number
  default     = 30
}

variable "log_retention_days" {
  description = "Lambda のログ（CloudWatch Logs）の保持日数"
  type        = number
  default     = 7
}
