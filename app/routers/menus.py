
from fastapi import APIRouter, Depends
from sqlmodel import Session, select

from app.database import get_session
from app.models.menu import Menu
from app.models.menu_product import MenuProduct
from app.models.product import Product
from app.schemas.menu import MenuResponse, MenuProductResponse


router = APIRouter(
    prefix="/menus",
    tags=["Menus"]
)

@router.get("", response_model=list[MenuResponse])
def get_menus(
    session: Session = Depends(get_session)
):
    """
    Retourne tous les menus avec leurs produits associés.
    """

    # 1. Récupérer tous les menus
    menus = session.exec(select(Menu)).all()

    result = []

    # 2. Parcourir chaque menu
    for menu in menus:

        # 3. Récupérer les produits associés au menu
        statement = (
            select(Product, MenuProduct)
            .join(
                MenuProduct,
                Product.id_product == MenuProduct.id_product
            )
            .where(MenuProduct.id_menu == menu.id_menu)
        )

        associations = session.exec(statement).all()

        # 4. Construire la liste des produits du menu
        products = []

        for product, association in associations:
            products.append(
                MenuProductResponse(
                    id_product=product.id_product,
                    name=product.name,
                    quantity=association.quantity
                )
            )

        # 5. Construire le menu complet
        result.append(
            MenuResponse(
                id_menu=menu.id_menu,
                name=menu.name,
                price=menu.price,
                availability=menu.availability,
                start_date=menu.start_date,
                end_date=menu.end_date,
                products=products
            )
        )

    return result
