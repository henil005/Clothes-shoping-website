"""
URL configuration for clothingstore project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.2/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""

# clothingstore/urls.py
from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import path
from shop import views
from django.contrib.auth import views as auth_views
from django.contrib.auth.views import LoginView, LogoutView
from django.contrib import messages



class CustomLoginView(LoginView):
    def form_valid(self, form):
        messages.success(self.request, "Login successful!")
        return super().form_valid(form)


from django.contrib.auth import logout
from django.shortcuts import redirect
from django.contrib import messages
from django.views import View

class CustomLogoutView(View):
    def get(self, request, *args, **kwargs):
        logout(request)
        messages.success(request, "Logged out successfully.")
        return redirect('home')  # or redirect to 'login' or wherever you want


urlpatterns = [
    path('register/', views.register_view, name='register'),
    # path('login/', auth_views.LoginView.as_view(template_name='shop/login.html'), name='login'),
    # path('logout/', auth_views.LogoutView.as_view(), name='logout'),
    path('admin/', admin.site.urls),
    path('cart/', views.view_cart, name='view_cart'),
    path('profile/', views.profile_view, name='profile'),
    path('remove-from-cart/<int:product_id>/', views.remove_from_cart, name='remove_from_cart'),
    path('category/<int:category_id>/', views.filtered_products, name='filtered_products'),
    path('apply-coupon/', views.apply_coupon, name='apply_coupon'),
    path('checkout/', views.place_order, name='place_order'),
    path('thank-you/', views.thank_you, name='thank_you'),
    path('my-orders/', views.order_history, name='order_history'),
    path('', views.home, name='home'),
    # clothingstore/urls.py
    path('add-to-cart/<int:product_id>/', views.add_to_cart, name='add_to_cart'),
    path('login/', CustomLoginView.as_view(template_name='shop/login.html'), name='login'),
    path('logout/', CustomLogoutView.as_view(), name='logout'),
    path('about/', views.about_us, name='about_us'),
]+ static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
LOGOUT_REDIRECT_URL = '/'

