from django.urls import path
from . import views

app_name = "shop"

urlpatterns = [
    path("", views.index, name="index"),
    path("produit/<int:produit_id>/", views.produit_detail, name="produit_detail"),
    path("panier/", views.voir_panier, name="voir_panier"),
    path("panier/ajouter/<int:produit_id>/", views.ajouter_au_panier, name="ajouter_au_panier"),
    path("passer_commande/", views.passer_commande, name="passer_commande"),
    path("paiement/<int:commande_id>/", views.paiement, name="paiement"),
    path("facture/<int:commande_id>/", views.facture_html, name="facture_html"),
    path("dashboard/", views.dashboard, name="dashboard"),

]
