from tkinter import Image
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import HttpResponse
from django.utils import timezone
from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet
from .models import Produit, Commande, LigneCommande
import os


# ----------------- PRODUITS -----------------
def index(request):
    produits = Produit.objects.all()
    return render(request, "shop/index.html", {"produits": produits})

def produit_detail(request, produit_id):
    produit = get_object_or_404(Produit, pk=produit_id)
    return render(request, "shop/produit_detail.html", {"produit": produit})


# ----------------- PANIER -----------------
@login_required
def ajouter_au_panier(request, produit_id):
    produit = get_object_or_404(Produit, id=produit_id)
    panier = request.session.get("panier", {})
    panier[str(produit.id)] = panier.get(str(produit.id), 0) + 1
    request.session["panier"] = panier
    messages.success(request, f"{produit.nom} ajouté au panier.")
    return redirect("shop:voir_panier")

@login_required
def voir_panier(request):
    panier = request.session.get("panier", {})
    lignes = []
    total = 0
    for pid, qty in panier.items():
        produit = get_object_or_404(Produit, id=int(pid))
        sous_total = produit.prix * qty
        lignes.append({"produit": produit, "quantite": qty, "sous_total": sous_total})
        total += sous_total
    return render(request, "shop/panier.html", {"lignes": lignes, "total": total})


# ----------------- PASSER COMMANDE -----------------
@login_required
def passer_commande(request):
    panier = request.session.get("panier", {})
    if not panier:
        messages.warning(request, "Votre panier est vide.")
        return redirect("shop:voir_panier")

    commande = Commande.objects.create(
        utilisateur=request.user,
        est_payee=False,
        date_commande=timezone.now(),
    )

    total = 0
    for pid, qty in panier.items():
        produit = get_object_or_404(Produit, id=int(pid))
        sous_total = produit.prix * qty
        LigneCommande.objects.create(
            commande=commande,
            produit=produit,
            quantite=qty
        )
        total += sous_total

    request.session["panier"] = {}  # vider le panier
    messages.success(request, f"Commande #{commande.id} créée. Total : {total} Ar")
    return redirect("shop:paiement", commande_id=commande.id)


# ----------------- PAIEMENT -----------------
@login_required
def paiement(request, commande_id):
    commande = get_object_or_404(Commande, id=commande_id, utilisateur=request.user, est_payee=False)
    if request.method == "POST":
        commande.est_payee = True
        commande.date_commande = timezone.now()
        commande.save()
        
        # Vider le panier
        request.session["panier"] = {}

        messages.success(request, "Paiement validé ✅")
        return redirect("shop:facture_html", commande_id=commande.id)
    return render(request, "shop/paiement.html", {"commande": commande})


# ----------------- FACTURE HTML -----------------
@login_required
def facture_html(request, commande_id):
    commande = get_object_or_404(Commande, id=commande_id, utilisateur=request.user)
    lignes = []
    total = 0
    for ligne in commande.lignes.all():
        sous_total = ligne.quantite * ligne.produit.prix
        total += sous_total
        lignes.append({
            "nom": ligne.produit.nom,
            "quantite": ligne.quantite,
            "prix_unitaire": ligne.produit.prix,
            "sous_total": sous_total,
        })
    return render(request, "shop/facture.html", {
        "commande": commande,
        "lignes_facture": lignes,
        "total_general": total,
    })


# ----------------- FACTURE PDF -----------------
@login_required
def facture(request, commande_id):
    commande = get_object_or_404(Commande, id=commande_id, utilisateur=request.user, est_payee=True)
    response = HttpResponse(content_type="application/pdf")
    response["Content-Disposition"] = f'attachment; filename="facture_{commande.id}.pdf"'

    doc = SimpleDocTemplate(response, pagesize=A4)
    elements = []
    styles = getSampleStyleSheet()

    
    # Logo (si tu as une image dans static/shop/logo.png)
    logo_path = os.path.join("shop/static/shop/logo.png")
    if os.path.exists(logo_path):
        elements.append(Image(logo_path, width=120, height=60))
        elements.append(Spacer(1, 20))

    elements.append(Paragraph(f"Facture #{commande.id}", styles["Title"]))
    elements.append(Spacer(1, 12))
    elements.append(Paragraph(f"Client : {commande.utilisateur.username}", styles["Normal"]))
    elements.append(Paragraph(f"Date : {commande.date_commande.strftime('%d/%m/%Y')}", styles["Normal"]))
    elements.append(Spacer(1, 12))

    data = [["Produit", "Quantité", "Prix", "Sous-total"]]
    total = 0
    for ligne in commande.lignes.all():
        sous_total = ligne.quantite * ligne.produit.prix
        data.append([ligne.produit.nom, ligne.quantite, f"{ligne.produit.prix} Ar", f"{sous_total} Ar"])
        total += sous_total

    table = Table(data)
    table.setStyle(TableStyle([
        ("BACKGROUND", (0,0), (-1,0), colors.grey),
        ("TEXTCOLOR", (0,0), (-1,0), colors.whitesmoke),
        ("ALIGN", (0,0), (-1,-1), "CENTER"),
        ("GRID", (0,0), (-1,-1), 1, colors.black),
        ("FONTNAME", (0,0), (-1,0), "Helvetica-Bold"),
        ("BACKGROUND", (0,1), (-1,-1), colors.whitesmoke),
    ]))

    elements.append(table)
    elements.append(Spacer(1, 12))
    elements.append(Paragraph(f"Total : {total} Ar", styles["Heading2"]))

    doc.build(elements)
    return response


# ----------------- DASHBOARD -----------------
@login_required
def dashboard(request):
    commandes = Commande.objects.filter(utilisateur=request.user, est_payee=True).order_by("-date_commande")
    total_ventes = sum([sum([ligne.quantite * ligne.produit.prix for ligne in cmd.lignes.all()]) for cmd in commandes])
    return render(request, "shop/dashboard.html", {"commandes": commandes, "total_ventes": total_ventes})
