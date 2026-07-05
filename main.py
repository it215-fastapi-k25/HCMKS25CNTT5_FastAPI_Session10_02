import logging
from fastapi import FastAPI, HTTPException, Depends, status
from sqlalchemy import create_engine, Column, Integer, String
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import declarative_base, sessionmaker, Session

logger = logging.getLogger("uvicorn.error")

DATABASE_URL = "mysql+pymysql://root:Quocthinh3010%40@localhost/ecommerce_db"
engine = create_engine(DATABASE_URL, pool_pre_ping=True)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


class OrderModel(Base):
    __tablename__ = "orders"

    id = Column(Integer, primary_key=True)
    customer_name = Column(String(100))
    total_price = Column(Integer)


app = FastAPI()


# Dependency: mở/đóng Session an toàn cho từng request
def get_db(): 
    db = SessionLocal()
    try: 
        yield db  
    finally: 
        db.close() 


def find_order_by_id(db: Session, order_id: int):
    """Helper truy vấn an toàn - trả về None nếu không tìm thấy."""
    return db.query(OrderModel).filter(OrderModel.id == order_id).first()


@app.get("/orders/{order_id}")
def get_order_detail(order_id: int, db: Session = Depends(get_db)):
    try:
        order = find_order_by_id(db, order_id)
    except SQLAlchemyError:
        # OWASP A05: không để lộ chi tiết lỗi thật (connection string, schema...)
        logger.exception(f"Lỗi truy vấn database khi lấy order_id={order_id}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Đã có lỗi xảy ra ở hệ thống, vui lòng thử lại sau",
        )

    if order is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Không tìm thấy đơn hàng với id = {order_id}",
        )

    return {
        "id": order.id,
        "customer": order.customer_name,
        "total_price": order.total_price,
    }