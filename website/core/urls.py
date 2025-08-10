from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('products/', views.product_list, name='product_list'),
    path('productlistview/',views.product_detail_view, name="productlistview"),
    path('product/<int:pk>/', views.product_detail, name='product_detail'),
    path('add-to-cart/<int:product_id>/', views.add_to_cart, name='add_to_cart'),
    path('my-cart/', views.my_cart, name='my_cart'),
    path('register/', views.register_view, name='register'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path("cart/remove/<int:item_id>/", views.remove_from_cart, name="remove_from_cart"),
    path("cart/save/<int:item_id>/", views.save_for_later, name="save_for_later"),
    path('update-cart/<int:item_id>/', views.update_cart_quantity, name='update_cart_quantity'),




]
