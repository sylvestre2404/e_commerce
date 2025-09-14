from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone

class Produit(models.Model):
    nom = models.CharField(max_length=100)
    description = models.TextField()
    prix = models.DecimalField(max_digits=10, decimal_places=2)
    quantite_stock = models.IntegerField(default=0)

    def __str__(self):
        return self.nom

class Commande(models.Model):
    utilisateur = models.ForeignKey(User, on_delete=models.CASCADE)  # Champ explicite
    date_commande = models.DateTimeField(default=timezone.now)
    est_payee = models.BooleanField(default=False)
    numero_facture = models.CharField(max_length=20, unique=True, blank=True, null=True)

    def save(self, *args, **kwargs): 
        if not self.numero_facture:
            annee = timezone.now().year
            count = Commande.objects.filter(date_commande__year=annee).count() + 1
            self.numero_facture = f"FAC-{annee}-{count:03d}"
        super().save(*args, **kwargs)

    def __str__(self):
        return f"Commande {self.numero_facture} par {self.utilisateur.username}"

class LigneCommande(models.Model):
    commande = models.ForeignKey(Commande, on_delete=models.CASCADE, related_name="lignes")
    produit = models.ForeignKey(Produit, on_delete=models.CASCADE)
    quantite = models.PositiveIntegerField()

    def __str__(self):
        return f"{self.quantite} x {self.produit.nom}"
