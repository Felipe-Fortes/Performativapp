import os
from spotipy import Spotify
from dotenv import load_dotenv
from spotipy.oauth2 import SpotifyOAuth
from flask import Flask, request, session, redirect, url_for
from spotipy.cache_handler import FlaskSessionCacheHandler
from google import genai

load_dotenv()

app = Flask(__name__)
app.config['SECRET_KEY'] = os.getenv("SECRET_KEY", "dev-fallback-key")

client_id = os.getenv("CLIENT_ID")
client_secret = os.getenv("CLIENT_SECRET")
redirect_uri = os.getenv("REDIRECT_URI")
scope="user-library-read user-top-read"
gemini_api_key = os.getenv("GEMINI_API_KEY")
client = genai.Client(api_key=gemini_api_key)

cache_handler = FlaskSessionCacheHandler(session)

sp_oauth = SpotifyOAuth(
    client_id=client_id,
    client_secret=client_secret,
    redirect_uri=redirect_uri,
    scope=scope,
    cache_handler=cache_handler,
    show_dialog=True
)

sp = Spotify(auth_manager=sp_oauth)

def fetch_top_songs():
    topsongs = sp.current_user_top_tracks(limit=50, offset=0, time_range='medium_term')
    return [f"{idx + 1}. {item['name']} - {item['artists'][0]['name']}" for idx, item in enumerate(topsongs['items'])]

def build_roast(persona: str, topsongs_info: list[str]) -> str:
    prompt = f"""
    Persona: {persona}
    Tarefa: Fazer um roast engraçado baseado nos gostos musicais abaixo.
    Top músicas:
    {chr(10).join(topsongs_info)}
    """
    try:
        result = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=prompt,
        )
        return result.text
    except Exception as e:
        return f"Erro ao gerar roast: {str(e)}"


@app.route('/')
def home():
    token = cache_handler.get_cached_token()
    if not token or not sp_oauth.validate_token(token):
        auth_url = sp_oauth.get_authorize_url()
        return redirect(auth_url)
    return redirect(url_for('roast'))

@app.route('/callback')
def callback():
    sp_oauth.get_access_token(request.args.get('code'))
    return redirect(url_for('roast'))

@app.route('/lista')
def mostrar_lista():
    token = cache_handler.get_cached_token()
    if not token or not sp_oauth.validate_token(token):
        auth_url = sp_oauth.get_authorize_url()
        return redirect(auth_url)
    
    topsongs_info = fetch_top_songs()
    return '<br>'.join(topsongs_info)

@app.route('/roast')
def roast():
    token = cache_handler.get_cached_token()
    if not token or not sp_oauth.validate_token(token):
        auth_url = sp_oauth.get_authorize_url()
        return redirect(auth_url)

    persona = request.args.get("persona", "um crítico musical sarcástico").strip()
    topsongs_info = fetch_top_songs()
    roast_text = build_roast(persona, topsongs_info)
    return f"""
    <h2>SEJE COZINHADO</h2>
    <p>{roast_text.replace(chr(10), '<br>')}</p>
    <a href="/lista"><button>Ver Lista de Músicas</button></a>
    """

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('home'))


if __name__ == "__main__":
    if not all([client_id, client_secret, redirect_uri, gemini_api_key]):
        raise ValueError("Faltam variáveis de ambiente. Verifique .env")
    debug_mode = os.getenv("FLASK_DEBUG", "false").lower() == "true"
    app.run(debug=debug_mode)


