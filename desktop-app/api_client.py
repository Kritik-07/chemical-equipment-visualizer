import requests

class APIClient:
    BASE_URL = "http://localhost:8000/api/"

    def __init__(self):
        self.token = None

    def login(self, username, password):
        url = f"{self.BASE_URL}api-token-auth/"
        response = requests.post(url, data={'username': username, 'password': password})
        if response.status_code == 200:
            self.token = response.json()['token']
            return True
        return False

    def get_headers(self):
        return {'Authorization': f'Token {self.token}'}

    def upload_file(self, file_path):
        url = f"{self.BASE_URL}upload/"
        files = {'file': open(file_path, 'rb')}
        response = requests.post(url, headers=self.get_headers(), files=files)
        return response

    def get_summary(self, dataset_id):
        url = f"{self.BASE_URL}summary/{dataset_id}/"
        response = requests.get(url, headers=self.get_headers())
        return response.json()

    def get_history(self):
        url = f"{self.BASE_URL}history/"
        response = requests.get(url, headers=self.get_headers())
        return response.json()
