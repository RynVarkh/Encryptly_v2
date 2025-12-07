from django.shortcuts import render, redirect, get_object_or_404
from django.http import JsonResponse
from django.contrib import messages
from django.views.decorators.csrf import ensure_csrf_cookie
from django.views.decorators.http import require_POST
import json

from .models import PasswordEntry
from .utils.generator import generate_password
from .utils.encryption import Encryptor

encryptor = Encryptor()

@ensure_csrf_cookie
def index(request):
    """
    Landing page: Ask for App Name -> Generate Password.
    """
    return render(request, "PassGen/index.html")

def password_list(request):
    """
    Show all saved passwords with their app names.
    Decrypts for display.
    """
    entries = PasswordEntry.objects.all()
    decrypted_entries = []
    
    for entry in entries:
        try:
            # Add a dynamic attribute for the template
            entry.decrypted_password = encryptor.decrypt(entry.password)
            decrypted_entries.append(entry)
        except Exception:
            entry.decrypted_password = "Error Decrypting"
            decrypted_entries.append(entry)
            
    return render(request, "PassGen/list.html", {"passwords": decrypted_entries})

def generate_api(request):
    """
    API to generate specific 16-char password.
    Requires app_name just to confirm intent? 
    Actually requirements say 'ask for app name before generating'. 
    We can pass it back or just use it in the frontend state.
    """
    password = generate_password(length=16)
    return JsonResponse({"password": password})

@require_POST
def save_password(request):
    try:
        data = json.loads(request.body)
        app_name = data.get("app_name", "").strip()
        username = data.get("username", "").strip()
        password = data.get("password", "")
        
        if not app_name:
            return JsonResponse({"status": "error", "message": "App Name is required"}, status=400)
        if not password:
            return JsonResponse({"status": "error", "message": "No password to save"}, status=400)
            
        # Encrypt
        encrypted_pw = encryptor.encrypt(password)
        
        PasswordEntry.objects.create(
            app_name=app_name,
            username=username,
            password=encrypted_pw
        )
        return JsonResponse({"status": "success", "message": "Password saved to Vault"})
            
    except Exception as e:
        return JsonResponse({"status": "error", "message": str(e)}, status=500)

def delete_password(request, password_id):
    entry = get_object_or_404(PasswordEntry, id=password_id)
    entry.delete()
    messages.success(request, "Password deleted.")
    return redirect('list')