
from datetime import date

from fastapi import APIRouter, Depends, HTTPException
from sqlmodel import Session, select

from app.database import get_session
from app.services.auth_dependencies import get_current_user

from app.models.order import CustomerOrder
from app.models.product import Product
from app.models.menu import Menu
from app.models.menu_product import MenuProduct
from app.models.closure import Closure

from app.schemas.orders import OrderCreate, OrderResponse


router = APIRouter(prefix="/orders", tags=["Réservations"])


@router.post("", response_model=OrderResponse, status_code=201)
def create_order(
    data: OrderCreate,
    current_user: dict = Depends(get_current_user),
    session: Session = Depends(get_session)
):
    # Un seul produit OU un seul menu
    if bool(data.id_product) == bool(data.id_menu):
        raise HTTPException(
            status_code=422,
            detail="Choisissez un produit ou un menu."
        )

    # Vérifier la date
    try:
        pickup_date = date.fromisoformat(data.pickup_date)
    except ValueError:
        raise HTTPException(
            status_code=422,
            detail="Format de date invalide. Utilisez YYYY-MM-DD."
        )

    today = date.today()

    if pickup_date <= today:
        raise HTTPException(
            status_code=422,
            detail="La date de retrait doit être future."
        )

    pickup_date_str = pickup_date.isoformat()

    # Vérifier si l'établissement est fermé
    closure = session.exec(
        select(Closure).where(
            Closure.closure_date == pickup_date_str
        )
    ).first()

    if closure:
        raise HTTPException(
            status_code=409,
            detail="L'établissement est fermé à cette date."
        )

    # Réservation d'un produit
    if data.id_product:
        product = session.get(Product, data.id_product)

        if not product:
            raise HTTPException(404, "Produit introuvable.")

        if product.availability != 1 or product.stock < 1:
            raise HTTPException(409, "Produit indisponible.")

        unit_price = product.price
        item_name = product.name
        product.stock -= 1

        order = CustomerOrder(
            order_date=today.isoformat(),
            pickup_date=pickup_date_str,
            unit_price=unit_price,
            id_user=current_user["username"],
            id_product=product.id_product,
            id_menu=None
        )

    # Réservation d'un menu
    else:
        menu = session.get(Menu, data.id_menu)

        if not menu:
            raise HTTPException(404, "Menu introuvable.")

        if menu.availability != 1:
            raise HTTPException(409, "Menu indisponible.")

        if menu.start_date and pickup_date_str < menu.start_date:
            raise HTTPException(409, "Menu non disponible à cette date.")

        if menu.end_date and pickup_date_str > menu.end_date:
            raise HTTPException(409, "Menu non disponible à cette date.")

        # Vérifier les produits nécessaires au menu
        associations = session.exec(
            select(MenuProduct).where(
                MenuProduct.id_menu == menu.id_menu
            )
        ).all()

        for association in associations:
            product = session.get(Product, association.id_product)

            if (
                not product
                or product.availability != 1
                or product.stock < association.quantity
            ):
                raise HTTPException(
                    status_code=409,
                    detail="Un produit composant ce menu est indisponible."
                )

        # Déduire les quantités du stock
        for association in associations:
            product = session.get(Product, association.id_product)
            product.stock -= association.quantity

        unit_price = menu.price
        item_name = menu.name

        order = CustomerOrder(
            order_date=today.isoformat(),
            pickup_date=pickup_date_str,
            unit_price=unit_price,
            id_user=current_user["username"],
            id_product=None,
            id_menu=menu.id_menu
        )

    session.add(order)
    session.commit()
    session.refresh(order)

    return OrderResponse(
        id_order=order.id_order,
        order_date=order.order_date,
        pickup_date=order.pickup_date,
        unit_price=order.unit_price,
        status=order.status,
        id_product=order.id_product,
        id_menu=order.id_menu,
        name=item_name
    )


@router.get("/me", response_model=list[OrderResponse])
def get_my_orders(
    current_user: dict = Depends(get_current_user),
    session: Session = Depends(get_session)
):
    orders = session.exec(
        select(CustomerOrder)
        .where(CustomerOrder.id_user == current_user["username"])
        .order_by(CustomerOrder.id_order.desc())
    ).all()

    results = []

    for order in orders:
        if order.id_product:
            product = session.get(Product, order.id_product)
            item_name = product.name if product else "Produit supprimé"
        else:
            menu = session.get(Menu, order.id_menu)
            item_name = menu.name if menu else "Menu supprimé"

        results.append(
            OrderResponse(
                id_order=order.id_order,
                order_date=order.order_date,
                pickup_date=order.pickup_date,
                unit_price=order.unit_price,
                status=order.status,
                id_product=order.id_product,
                id_menu=order.id_menu,
                name=item_name
            )
        )

    return results
