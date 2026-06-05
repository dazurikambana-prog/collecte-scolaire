"""Point d'extension — Export PDF « au millimètre près ».

Stratégie : un gabarit HTML/CSS strictement identique au formulaire (même
en-tête officiel `frontend/assets/img/header-officiel.jpg`, mêmes tableaux,
mêmes zones de signature) est rempli avec les données du rapport puis converti
en PDF.

Implémentation recommandée : WeasyPrint
    from weasyprint import HTML
    HTML(string=html_rempli, base_url=FRONTEND_DIR).write_pdf(chemin_sortie)

À brancher sur une route :  GET /api/rapports/{id}/export.pdf
"""
