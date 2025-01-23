from pydantic import BaseModel, ConfigDict


class ProductBaseSchema(BaseModel):
    name: str
    description: str
    price: int


class ProductCreateOrUpdateSchema(ProductBaseSchema):
    pass


class ProductSchema(ProductBaseSchema):
    model_config = ConfigDict(from_attributes=True)
    id: int


class ProductUpdatePartialSchema(ProductCreateOrUpdateSchema):
    name: str | None = None
    description: str | None = None
    price: int | None = None
