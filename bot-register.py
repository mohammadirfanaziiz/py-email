import requests
from bs4 import BeautifulSoup
import random
import string
import time

BASE_URL = "http://127.0.0.1:8000"
REGISTER_URL = f"{BASE_URL}/register"

def random_password(length=8):
    chars = string.ascii_letters + string.digits
    return ''.join(random.choice(chars) for _ in range(length))

def random_email():
    return f"bot{random.randint(1000,9999)}@gmail.com"

def get_csrf_token(session):
    resp = session.get(REGISTER_URL)
    soup = BeautifulSoup(resp.text, 'html.parser')
    token_tag = soup.find('input', {'name': '_token'})
    if token_tag:
        return token_tag['value']
    return None

# Looping
def register_bot(count=10, delay=1):
    session = requests.Session()
    
    for i in range(1, count+1):
        csrf_token = get_csrf_token(session)
        if not csrf_token:
            print(f"[{i}] Gagal ambil CSRF token")
            continue
        
        email = random_email()
        password = random_password()
        data = {
            "_token": csrf_token,
            "name": f"Bot{i}",
            "email": email,
            "password": password,
            "password_confirmation": password
        }
        
        resp = session.post(REGISTER_URL, data=data, allow_redirects=True)
        
        # cek beneran berhasil
        if "users" in resp.text or "dashboard" in resp.url or resp.history:
            # Laravel redirect biasanya masuk resp.history
            print(f"[{i}] REGISTER OK -> email={email} pwd={password}")
        elif resp.status_code == 419:
            print(f"[{i}] 419 Page Expired, retrying...")
            csrf_token = get_csrf_token(session)
            data["_token"] = csrf_token
            resp = session.post(REGISTER_URL, data=data, allow_redirects=True)
            if "users" in resp.text or "dashboard" in resp.url or resp.history:
                print(f"[{i}] REGISTER OK (retry) -> email={email} pwd={password}")
            else:
                print(f"[{i}] Gagal register (retry)")
        else:
            print(f"[{i}] Gagal register -> status={resp.status_code}")
        
        time.sleep(delay)

if __name__ == "__main__":
    register_bot(count=20, delay=0.5)
