from django.shortcuts import redirect
from django.urls import reverse

class LoginRequiredMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        login_url = reverse('login')

        # ✅ Allow login page & admin
        if request.path == login_url or request.path.startswith('/admin/'):
            return self.get_response(request)

        # ✅ Check custom session
        if not request.session.get('user_id'):
            return redirect('login')

        return self.get_response(request)