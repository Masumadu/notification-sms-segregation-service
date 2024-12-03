import uuid

import sqlalchemy as sa

from app.core.database import Base, get_db_session

from .base_model import BaseModel


class NetworkPrefixModel(Base, BaseModel):
    __tablename__ = "network_prefixes"
    id = sa.Column(sa.UUID, primary_key=True, default=uuid.uuid4)
    name = sa.Column(sa.String, nullable=False)
    prefix = sa.Column(sa.String, nullable=False, unique=True)
    country = sa.Column(sa.String, default="ghana")
    is_active = sa.Column(
        sa.Boolean, nullable=False, default=True, server_default="True"
    )
    created_by = sa.Column(sa.String, nullable=True)
    updated_by = sa.Column(sa.String, nullable=True)

    @classmethod
    def get_recipient_prefix(cls):
        with get_db_session() as db_session:
            result = (
                db_session.query(cls)
                .with_entities(cls.name, sa.func.array_agg(cls.prefix).label("prefix"))
                .filter(sa.and_(cls.is_deleted == False, cls.is_active == True))  # noqa
                .group_by(cls.name)
                .all()
            )
        return result

    @classmethod
    def get_network_prefix(cls, prefix):
        with get_db_session() as db_session:
            return db_session.query(cls).filter(cls.prefix == prefix).first()
