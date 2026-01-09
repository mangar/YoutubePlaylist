import os
import google_auth_oauthlib.flow
import googleapiclient.discovery
import googleapiclient.errors
from google.auth.transport.requests import Request
import pickle

# Escopos necessários: 'readonly' para listar e 'youtube' para deletar
SCOPES = ["https://www.googleapis.com/auth/youtube.force-ssl"]

def get_authenticated_service():
    credentials = None
    # O arquivo token.pickle armazena os tokens de acesso do usuário
    if os.path.exists("token.pickle"):
        with open("token.pickle", "rb") as token:
            credentials = pickle.load(token)
            
    # Se não houver credenciais válidas, faz o login
    if not credentials or not credentials.valid:
        if credentials and credentials.expired and credentials.refresh_token:
            credentials.refresh(Request())
        else:
            flow = google_auth_oauthlib.flow.InstalledAppFlow.from_client_secrets_file(
                "client_secret.json", SCOPES)
            credentials = flow.run_local_server(port=0)
        
        # Salva as credenciais para o próximo acesso
        with open("token.pickle", "wb") as token:
            pickle.dump(credentials, token)

    return googleapiclient.discovery.build("youtube", "v3", credentials=credentials)

def list_my_playlists(youtube):
    """Lista TODAS as playlists do canal usando paginação"""
    all_playlists = []
    next_page_token = None
    
    try:
        print(f"{'Data Criac.':<20} | {'ID da Playlist':<40} | {'Título'}")
        print("-" * 90)

        while True:
            # Faz a requisição incluindo o pageToken (se houver)
            request = youtube.playlists().list(
                part="snippet,contentDetails",
                mine=True,
                maxResults=50,
                pageToken=next_page_token
            )
            response = request.execute()

            # Adiciona os itens desta página à nossa lista global
            items = response.get("items", [])
            all_playlists.extend(items)

            # Imprime os itens desta página
            for item in items:
                title = item["snippet"]["title"]
                pl_id = item["id"]
                published_at = item["snippet"]["publishedAt"].replace("T", " ").replace("Z", "")
                print(f"{pl_id:<40} | {published_at:<30} | {title}")

            # Verifica se existe uma próxima página
            next_page_token = response.get("nextPageToken")
            
            # Se não houver mais tokens, saímos do loop
            if not next_page_token:
                break

        print("-" * 90)
        print(f"Total de playlists encontradas: {len(all_playlists)}")
        return all_playlists

    except googleapiclient.errors.HttpError as e:
        print(f"Ocorreu um erro ao listar: {e}")
        return []
    



if __name__ == "__main__":
    # 1. Autenticar
    youtube_service = get_authenticated_service()

    # 2. Listar
    playlists = list_my_playlists(youtube_service)

    # 3. Exemplo de uso do método de delete (comentado por segurança)
    # id_para_deletar = "ID_DA_PLAYLIST_AQUI"
    # delete_playlist(youtube_service, id_para_deletar)