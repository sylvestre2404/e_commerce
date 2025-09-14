from django.contrib import admin
from .models import Produit, Commande, LigneCommande

@admin.register(Produit)
class ProduitAdmin(admin.ModelAdmin):
    list_display = ('nom', 'prix', 'quantite_stock')
    search_fields = ('nom',)

@admin.register(Commande)
class CommandeAdmin(admin.ModelAdmin):
    list_display = ('numero_facture', 'utilisateur', 'date_commande', 'est_payee')
    list_filter = ('est_payee', 'date_commande')
    search_fields = ('numero_facture', 'utilisateur__username')

@admin.register(LigneCommande)
class LigneCommandeAdmin(admin.ModelAdmin):
    list_display = ('commande', 'produit', 'quantite')
