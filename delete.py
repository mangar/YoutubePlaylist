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




def delete_playlists_from_file(youtube):
    """
    Lê o arquivo delete.txt, extrai o ID da playlist (antes do '|')
    e deleta cada uma delas.
    """
    file_path = "delete.txt"

    # Verifica se o arquivo existe
    if not os.path.exists(file_path):
        print(f"Erro: O arquivo '{file_path}' não foi encontrado no diretório.")
        return

    try:
        with open(file_path, "r", encoding="utf-8") as f:
            lines = f.readlines()

        if not lines:
            print("O arquivo delete.txt está vazio.")
            return

        for line in lines:
            # Pula linhas vazias
            if not line.strip():
                continue

            # Divide a linha no pipe '|' e pega a primeira parte (ID)
            if "|" in line:
                playlist_id = line.split("|")[0].strip()
                playlist_title = line.split("|")[1].strip()
            else:
                # Caso a linha contenha apenas o ID sem o pipe
                playlist_id = line.strip()
                playlist_title = "Título não informado"

            print(f"\nIniciando remoção: {playlist_title} ({playlist_id})")

            try:
                # Executa a chamada de delete da API
                request = youtube.playlists().delete(id=playlist_id)
                request.execute()
                print(f"Sucesso: Playlist removida.")
            except googleapiclient.errors.HttpError as e:
                if e.resp.status == 404:
                    print(f"Erro: Playlist {playlist_id} não encontrada (404).")
                elif e.resp.status == 403:
                    print(f"Erro: Permissão negada para deletar {playlist_id}. Verifique se você é o dono.")
                else:
                    print(f"Erro ao deletar {playlist_id}: {e}")

    except Exception as e:
        print(f"Ocorreu um erro ao ler o arquivo: {e}")

# No bloco principal, basta chamar o novo método:
if __name__ == "__main__":
    youtube_service = get_authenticated_service()
    
    # Chama o método que processa o arquivo txt
    delete_playlists_from_file(youtube_service)
