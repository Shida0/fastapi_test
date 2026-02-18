# Импортируем все модели, чтобы SQLAlchemy узнала о них
from user import User        # это импортирует user/__init__.py, который содержит User
from product import Product  # импортирует product/__init__.py, который содержит Product
from order import Order      # импортирует order/__init__.py, который содержит Order