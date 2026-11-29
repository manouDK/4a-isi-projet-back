
from fastapi import APIRouter, Depends, HTTPException, status
from sqlmodel import Session, select

from app.database import get_session
from app.models.product import Product
from app.models.menu_product import MenuProduct
from app.schemas.product import ProductCreate, ProductUpdate


# Création du routeur des produits
router = APIRouter(
    prefix="/products",
    tags=["Produits"]
)


# Récupérer tous les produits
@router.get("")
def get_products(
    session: Session = Depends(get_session)
):
    """
    Retourne la liste des produits enregistrés dans SQLite.
    """

    statement = select(Product)

    products = session.exec(statement).all()

    return products


@router.post("", status_code=status.HTTP_201_CREATED)
def create_product(
    product_data: ProductCreate,
    session: Session = Depends(get_session)
):
    # Vérifier les données
    if product_data.price < 0 or product_data.stock < 0:
        raise HTTPException(
            status_code=422,
            detail="Le prix et le stock doivent être positifs."
        )

    if product_data.availability not in (0, 1):
        raise HTTPException(
            status_code=422,
            detail="La disponibilité doit être égale à 0 ou 1."
        )

    # Récupérer le dernier identifiant P numérique
    products = session.exec(select(Product)).all()

    numbers = [
        int(p.id_product[1:])
        for p in products
        if p.id_product.startswith("P")
        and p.id_product[1:].isdigit()
    ]

    next_id = max(numbers, default=0) + 1
    product_id = f"P{next_id}"

    # Créer le produit
    new_product = Product(
        id_product=product_id,
        name=product_data.name,
        price=product_data.price,
        stock=product_data.stock,
        availability=product_data.availability
    )

    session.add(new_product)
    session.commit()
    session.refresh(new_product)

    return new_product


@router.patch("/{product_id}")
def update_product(
    product_id: str,
    product_data: ProductUpdate,
    session: Session = Depends(get_session)
):
    # Rechercher le produit dans la base
    product = session.get(Product, product_id)

    # Vérifier que le produit existe
    if product is None:
        raise HTTPException(
            status_code=404,
            detail="Produit introuvable."
        )

    # Récupérer uniquement les champs envoyés
    updates = product_data.model_dump(exclude_unset=True)

    # Refuser une modification vide
    if not updates:
        raise HTTPException(
            status_code=422,
            detail="Aucune information à modifier."
        )

    # Vérifier les valeurs
    if "name" in updates and (
        not isinstance(updates["name"], str)
        or not updates["name"].strip()
    ):
        raise HTTPException(
            status_code=422,
            detail="Le nom du produit ne peut pas être vide."
        )

    if "price" in updates and (
        not isinstance(updates["price"], int)
        or isinstance(updates["price"], bool)
        or updates["price"] < 0
    ):
        raise HTTPException(
            status_code=422,
            detail="Le prix doit être un entier positif ou nul."
        )

    if "stock" in updates and (
        not isinstance(updates["stock"], int)
        or isinstance(updates["stock"], bool)
        or updates["stock"] < 0
    ):
        raise HTTPException(
            status_code=422,
            detail="Le stock doit être un entier positif ou nul."
        )

    if "availability" in updates and (
        updates["availability"] not in (0, 1)
        or isinstance(updates["availability"], bool)
    ):
        raise HTTPException(
            status_code=422,
            detail="La disponibilité doit être 0 ou 1."
        )

    # Appliquer les modifications
    for field, value in updates.items():
        setattr(product, field, value)

    # Enregistrer les changements
    session.add(product)
    session.commit()
    session.refresh(product)

    return product

@router.delete("/{product_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_product(
    product_id: str,
    session: Session = Depends(get_session)
):
    # 1. Vérifier que le produit existe
    product = session.get(Product, product_id)

    if product is None:
        raise HTTPException(
            status_code=404,
            detail="Produit introuvable."
        )

    # 2. Vérifier que le produit n'est utilisé dans aucun menu
    statement = select(MenuProduct).where(
        MenuProduct.id_product == product_id
    )

    menu_product = session.exec(statement).first()

    if menu_product:
        raise HTTPException(
            status_code=409,
            detail="Impossible de supprimer ce produit : il est utilisé dans un menu."
        )

    # 3. Supprimer le produit
    session.delete(product)
    session.commit()