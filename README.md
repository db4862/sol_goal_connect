# Goalconnect VPP Login System / ログインシステム

[English](#english) | [日本語](#日本語)

---

<a name="english"></a>
## 🇬🇧 English

### Overview

A secure authentication system for Goalconnect's Virtual Power Plant (VPP) energy management platform.

### Features

- ✅ User registration (email + password)
- ✅ Login / Logout
- ✅ Protected dashboard (authenticated access only)
- ✅ Session management (JWT + HttpOnly Cookies)

---

### Security Design

This system is designed for VPP infrastructure following **Security by Design** principles.

#### 1. Password Hashing (Argon2id)

```python
# Using pwdlib for Argon2id hashing
from pwdlib import PasswordHash
password_hash = PasswordHash.recommended()
```

- **Argon2id**: The most secure password hashing algorithm available
- **Automatic salt generation**: Unique salt for each password
- **Memory-hard**: Resistant to GPU/ASIC attacks

#### 2. SQL Injection Prevention

```python
# SQLAlchemy parameter binding
result = await db.execute(select(User).where(User.email == email))
```

- All user input is processed as parameters
- No raw SQL string concatenation

#### 3. CSRF Protection

```html
<!-- CSRF token in form body -->
<input type="hidden" name="csrf_token" value="{{ csrf_token }}">
```

- CSRF tokens required for all POST requests
- Tokens stored in HttpOnly cookies

#### 4. XSS Mitigation

```python
response.set_cookie(
    key="access_token",
    httponly=True,  # No JavaScript access
    samesite="lax"  # Cross-site request restriction
)
```

- JWT tokens stored in HttpOnly cookies
- Prevents token theft via JavaScript

#### 5. User Enumeration Prevention

```python
# Generic error message returned
"Incorrect email or password."
```

- Login failures don't distinguish between "user doesn't exist" and "wrong password"

---

### Tech Stack

| Category | Technology |
|----------|------------|
| Language | Python 3.13 |
| Framework | FastAPI |
| Templates | Jinja2 |
| Database | SQLite (aiosqlite) |
| ORM | SQLAlchemy 2.0 (Async) |
| Auth | JWT (PyJWT) |
| Password | Argon2id (pwdlib) |
| CSRF | fastapi-csrf-protect |
| Package Manager | uv |
| CSS | Pico.css |

---

### Setup

#### Requirements

- Fedora 42 (or compatible Linux)
- Python 3.13
- uv (package manager)

#### Installation

```bash
# 1. Clone repository
git clone https://github.com/db4862/sol_goal_connect.git
cd sol_goal_connect

# 2. Install dependencies
uv sync

# 3. Create test user (optional)
uv run python scripts/seed_user.py

# 4. Start application
uv run uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

#### Access URLs

- **Login**: http://localhost:8000/auth/login
- **Register**: http://localhost:8000/auth/register
- **Dashboard**: http://localhost:8000/auth/dashboard

---

### Test User

Running the seed script creates a test user:

| Field | Value |
|-------|-------|
| Email | test@goalconnect.energy |
| Password | password123 |

⚠️ **Delete this user in production environments**

---

### Project Structure

```
sol_goal_connect/
├── app/
│   ├── __init__.py
│   ├── main.py              # FastAPI entry point
│   ├── core/
│   │   ├── config.py        # Configuration management
│   │   ├── database.py      # DB connection settings
│   │   └── security.py      # JWT/Password hashing
│   ├── models/
│   │   └── user.py          # User model
│   ├── routers/
│   │   └── auth.py          # Auth routes
│   └── templates/
│       ├── base.html        # Base template
│       ├── login.html       # Login page
│       ├── register.html    # Registration page
│       └── dashboard.html   # Dashboard
├── scripts/
│   └── seed_user.py         # Test user creation
├── pyproject.toml           # Project configuration
├── uv.lock                  # Dependency lock
└── README.md                # This file
```

---

### Database Schema

#### users table

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| id | INTEGER | PRIMARY KEY, AUTO INCREMENT | User ID |
| email | VARCHAR(255) | UNIQUE, NOT NULL, INDEX | Email address |
| password_hash | VARCHAR(255) | NOT NULL | Argon2id hash |
| is_active | BOOLEAN | DEFAULT TRUE | Account active status |

---

### Authentication Flow

```
┌─────────────┐     ┌─────────────┐     ┌─────────────┐
│   Browser   │────▶│   FastAPI   │────▶│   SQLite    │
└─────────────┘     └─────────────┘     └─────────────┘
      │                    │                    │
      │ 1. GET /login      │                    │
      │◀───────────────────│                    │
      │   (CSRF Token)     │                    │
      │                    │                    │
      │ 2. POST /login     │                    │
      │   (email, pass,    │                    │
      │    csrf_token)     │                    │
      │───────────────────▶│                    │
      │                    │ 3. SELECT user     │
      │                    │───────────────────▶│
      │                    │◀───────────────────│
      │                    │ 4. Verify Argon2   │
      │                    │                    │
      │ 5. Set-Cookie:     │                    │
      │    access_token    │                    │
      │◀───────────────────│                    │
      │   (HttpOnly JWT)   │                    │
      │                    │                    │
      │ 6. GET /dashboard  │                    │
      │   (with Cookie)    │                    │
      │───────────────────▶│                    │
      │                    │ 7. Verify JWT      │
      │ 8. Dashboard HTML  │                    │
      │◀───────────────────│                    │
```

---

### Production Deployment

When deploying to production, make the following changes:

#### 1. Change Secret Keys

Create a `.env` file:

```env
SECRET_KEY=your-super-secret-key-at-least-64-characters-long-random-string
CSRF_SECRET_KEY=another-different-secret-key-for-csrf-protection
```

#### 2. Update Cookie Settings

In `app/core/config.py`:
```python
COOKIE_SECURE: bool = True  # Requires HTTPS
```

#### 3. Database Migration

Consider migrating to PostgreSQL or another production-grade database.

---

### GenAI Usage Disclosure

This project was developed with assistance from generative AI (Claude).

#### Example Prompts Used

1. **Architecture Design**
   > "What are the best practices for implementing JWT authentication with CSRF protection in FastAPI?"

2. **Security Implementation**
   > "How to implement Argon2id password hashing using pwdlib instead of passlib in Python 3.13?"

3. **Error Handling**
   > "How to design login error messages to prevent user enumeration attacks?"

---

<a name="日本語"></a>
## 🇯🇵 日本語

### 概要

Goalconnect 仮想発電所（VPP）エネルギー管理システムの認証機能を実装したWebアプリケーションです。

### 主な機能

- ✅ ユーザー登録（メールアドレス + パスワード）
- ✅ ログイン / ログアウト
- ✅ ダッシュボード（認証後のみアクセス可能）
- ✅ セッション管理（JWT + HttpOnly Cookie）

---

### セキュリティ設計

本システムはエネルギーインフラを管理するVPPシステムを想定し、**Security by Design** の原則に基づいて設計されています。

#### 1. パスワードハッシュ化（Argon2id）

```python
# pwdlib を使用した Argon2id ハッシュ化
from pwdlib import PasswordHash
password_hash = PasswordHash.recommended()
```

- **Argon2id**: 現在最も安全なパスワードハッシュアルゴリズム
- **自動ソルト生成**: 各パスワードに固有のソルトを付与
- **メモリハード**: GPU/ASIC攻撃に対する耐性

#### 2. SQLインジェクション対策

```python
# SQLAlchemy のパラメータバインディング
result = await db.execute(select(User).where(User.email == email))
```

- ユーザー入力は全てパラメータとして処理
- 生のSQL文字列結合は使用しない

#### 3. CSRF対策

```html
<!-- フォームボディにCSRFトークン -->
<input type="hidden" name="csrf_token" value="{{ csrf_token }}">
```

- 全POSTリクエストにCSRFトークンを要求
- トークンはHttpOnly Cookieに保存

#### 4. XSS対策

```python
response.set_cookie(
    key="access_token",
    httponly=True,  # JavaScriptからアクセス不可
    samesite="lax"  # クロスサイトリクエスト制限
)
```

- JWTトークンはHttpOnly Cookieに保存
- JavaScriptからのトークン窃取を防止

#### 5. ユーザー列挙攻撃対策

```python
# 汎用的なエラーメッセージを返却
"メールアドレスまたはパスワードが正しくありません。"
```

- ログイン失敗時に「ユーザーが存在しない」か「パスワードが違う」かを区別しない

---

### 技術スタック

| カテゴリ | 技術 |
|---------|------|
| 言語 | Python 3.13 |
| フレームワーク | FastAPI |
| テンプレート | Jinja2 |
| データベース | SQLite (aiosqlite) |
| ORM | SQLAlchemy 2.0 (Async) |
| 認証 | JWT (PyJWT) |
| パスワード | Argon2id (pwdlib) |
| CSRF保護 | fastapi-csrf-protect |
| パッケージ管理 | uv |
| CSS | Pico.css |

---

### 環境構築

#### 必要条件

- Fedora 42 (または互換Linux)
- Python 3.13
- uv (パッケージマネージャ)

#### インストール手順

```bash
# 1. リポジトリのクローン
git clone https://github.com/db4862/sol_goal_connect.git
cd sol_goal_connect

# 2. 依存関係のインストール
uv sync

# 3. テストユーザーの作成（オプション）
uv run python scripts/seed_user.py

# 4. アプリケーションの起動
uv run uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

#### アクセス

ブラウザで以下のURLにアクセスしてください：

- **ログイン画面**: http://localhost:8000/auth/login
- **新規登録画面**: http://localhost:8000/auth/register
- **ダッシュボード**: http://localhost:8000/auth/dashboard

---

### テストユーザー

シードスクリプトを実行すると、以下のテストユーザーが作成されます：

| 項目 | 値 |
|------|-----|
| メールアドレス | test@goalconnect.energy |
| パスワード | password123 |

⚠️ **本番環境では必ずこのユーザーを削除してください**

---

### プロジェクト構造

```
sol_goal_connect/
├── app/
│   ├── __init__.py
│   ├── main.py              # FastAPIエントリーポイント
│   ├── core/
│   │   ├── config.py        # 設定管理
│   │   ├── database.py      # DB接続設定
│   │   └── security.py      # JWT/パスワードハッシュ
│   ├── models/
│   │   └── user.py          # Userモデル
│   ├── routers/
│   │   └── auth.py          # 認証ルーター
│   └── templates/
│       ├── base.html        # ベーステンプレート
│       ├── login.html       # ログイン画面
│       ├── register.html    # 登録画面
│       └── dashboard.html   # ダッシュボード
├── scripts/
│   └── seed_user.py         # テストユーザー作成
├── pyproject.toml           # プロジェクト設定
├── uv.lock                  # 依存関係ロック
└── README.md                # このファイル
```

---

### データベーススキーマ

#### users テーブル

| カラム | 型 | 制約 | 説明 |
|--------|-----|------|------|
| id | INTEGER | PRIMARY KEY, AUTO INCREMENT | ユーザーID |
| email | VARCHAR(255) | UNIQUE, NOT NULL, INDEX | メールアドレス |
| password_hash | VARCHAR(255) | NOT NULL | Argon2idハッシュ |
| is_active | BOOLEAN | DEFAULT TRUE | アカウント有効状態 |

---

### 認証フロー

```
┌─────────────┐     ┌─────────────┐     ┌─────────────┐
│   ブラウザ   │────▶│   FastAPI   │────▶│   SQLite    │
└─────────────┘     └─────────────┘     └─────────────┘
      │                    │                    │
      │ 1. GET /login      │                    │
      │◀───────────────────│                    │
      │   (CSRF Token)     │                    │
      │                    │                    │
      │ 2. POST /login     │                    │
      │   (email, pass,    │                    │
      │    csrf_token)     │                    │
      │───────────────────▶│                    │
      │                    │ 3. SELECT user     │
      │                    │───────────────────▶│
      │                    │◀───────────────────│
      │                    │ 4. Verify Argon2   │
      │                    │                    │
      │ 5. Set-Cookie:     │                    │
      │    access_token    │                    │
      │◀───────────────────│                    │
      │   (HttpOnly JWT)   │                    │
      │                    │                    │
      │ 6. GET /dashboard  │                    │
      │   (with Cookie)    │                    │
      │───────────────────▶│                    │
      │                    │ 7. Verify JWT      │
      │ 8. Dashboard HTML  │                    │
      │◀───────────────────│                    │
```

---

### 本番環境への移行

本番環境にデプロイする際は、以下の変更を行ってください：

#### 1. シークレットキーの変更

`.env` ファイルを作成し、以下の環境変数を設定：

```env
SECRET_KEY=your-super-secret-key-at-least-64-characters-long-random-string
CSRF_SECRET_KEY=another-different-secret-key-for-csrf-protection
```

#### 2. Cookie設定の変更

`app/core/config.py`:
```python
COOKIE_SECURE: bool = True  # HTTPS必須
```

#### 3. データベースの変更

PostgreSQL等の本番向けデータベースへの移行を検討してください。

---

### 生成AIの使用について

本プロジェクトの開発には生成AI（Claude）を使用しました。

#### 使用したプロンプトの例

1. **アーキテクチャ設計**
   > "FastAPIでJWT認証とCSRF保護を実装する際のベストプラクティスを教えてください"

2. **セキュリティ実装**
   > "Python 3.13でpasslibの代わりにpwdlibを使用してArgon2idハッシュを実装する方法"

3. **エラーハンドリング**
   > "ユーザー列挙攻撃を防ぐためのログインエラーメッセージの設計"

---

## License / ライセンス

MIT License

---

## Contact / 連絡先

For questions or feedback, please feel free to reach out.

ご質問やフィードバックがございましたら、お気軽にお問い合わせください。
