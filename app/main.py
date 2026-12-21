from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from app.database import Base, SessionLocal, engine
from app.models.tour import Tour
from app.models.user import User
from app.routers import auth, cart, orders, tours
from app.security import hash_password

BASE_DIR = Path(__file__).resolve().parent

Base.metadata.create_all(bind=engine)

app = FastAPI(title="Туристік бағыттар сайты", version="1.0")
app.mount("/static", StaticFiles(directory=BASE_DIR / "static"), name="static")
templates = Jinja2Templates(directory=BASE_DIR / "templates")

app.include_router(auth.router)
app.include_router(tours.router)
app.include_router(cart.router)
app.include_router(orders.router)


def seed_data():
    """Бос дерекқорға әкімші мен демонстрациялық турларды қосады."""
    db = SessionLocal()
    try:
        if not db.query(User).filter(User.email == "admin@tours.kz").first():
            db.add(
                User(
                    email="admin@tours.kz",
                    full_name="Әкімші",
                    hashed_password=hash_password("admin123"),
                    role="admin",
                )
            )
        if db.query(Tour).count() == 0:
            db.add_all(
                [
                    Tour(title="Бурабай курортына демалыс", description="Көкшетау маңындағы таулы-көлді аймаққа үш күндік тур.", price=45000, country="Қазақстан", direction="kz", days=3),
                    Tour(title="Шарын шатқалы мен Көлсай көлдері", description="Алматы облысындағы табиғат нысандарына төрт күндік тур.", price=68000, country="Қазақстан", direction="kz", days=4),
                    Tour(title="Түркістанға зиярат туры", description="Қожа Ахмет Ясауи кесенесі мен тарихи орындарды аралау.", price=39000, country="Қазақстан", direction="kz", days=2),
                    Tour(title="Стамбул: қала мен Босфор", description="Тарихи орындар мен Босфор бойымен серуен.", price=189000, country="Түркия", direction="abroad", days=5),
                    Tour(title="Дубай: қала және шөл сафари", description="Қала аралау және шөлде сафари бағдарламасы.", price=320000, country="БАӘ", direction="abroad", days=6),
                    Tour(title="Анталия: теңіз жағалауында демалыс", description="Жеті күндік пляждық демалыс.", price=250000, country="Түркия", direction="abroad", days=7),
                ]
            )
        db.commit()
    finally:
        db.close()


seed_data()


@app.get("/", include_in_schema=False)
def index(request: Request):
    return templates.TemplateResponse(request, "index.html", {"title": "ТурЖоспар"})
