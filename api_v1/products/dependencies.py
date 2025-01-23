from typing import Annotated

from fastapi import HTTPException, status, Depends, Path
from sqlalchemy.ext.asyncio import AsyncSession

from api_v1.products import crud
from api_v1.products.models import Product
from utils.db_helper import db_helper


async def get_product_by_id(
    product_id: Annotated[int, Path], session: AsyncSession = Depends(db_helper.scoped_session_dependency)
) -> Product:
    product = await crud.get_product_by_id(session=session, product_id=product_id)

    if product:
        return product

    raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Product {product_id} not found!")
