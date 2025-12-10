# Performativapp

App Flask que autentica no Spotify, lê suas top músicas e usa Gemini para gerar um roast divertido com base no seu gosto musical.

## Pré-requisitos
- Python 3.11+ (recomendado usar venv)
- Dependências em requirements.txt (inclui `spotipy`, `Flask`, `google-genai`)
- Credenciais do Spotify API (Dashboard > Client ID/Secret e Redirect URI)
- Chave de API Gemini

## Configuração
1) Clone o projeto e crie um ambiente virtual (opcional, mas recomendado).
2) Instale as dependências: `pip install -r requirements.txt`.
3) Crie um arquivo `.env` na raiz com:
	```
	CLIENT_ID=<seu_client_id_spotify>
	CLIENT_SECRET=<seu_client_secret_spotify>
	REDIRECT_URI=<sua_redirect_uri>
	GEMINI_API_KEY=<sua_chave_gemini>
	```

## Execução
- Inicie o app: `python main.py`
- Acesse `http://localhost:5000` e faça login no Spotify.
- Endpoint principal: `/roast` (aceita query `persona` para mudar o tom do roast).
- Endpoint auxiliar: `/lista` mostra as top músicas que alimentam o roast.

## Notas
- O token do Spotify é mantido na sessão Flask.
- Modelo usado: `gemini-2.5-flash` via `google-genai`.