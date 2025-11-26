import os
from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)
app.config["SECRET_KEY"] = os.getenv("SECRET_KEY")
app.config["SQLALCHEMY_DATABASE_URI"] = os.getenv("DATABASE_URL")
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = os.getenv("TRACK_MODS")
db = SQLAlchemy(app)


class User(db.Model):
    __tablename__ = "users"
    id = db.Column(db.BigInteger, primary_key=True)
    name = db.Column(db.String(255), nullable=False)
    email = db.Column(db.String(255), nullable=False, unique=True)
    email_verified = db.Column(db.DateTime, nullable=True)
    password_hash = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(255), nullable=False)
    remember_token = db.Column(db.String(255), nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    updated_at = db.Column(
        db.DateTime, nullable=False, default=datetime.utcnow, onupdate=datetime.utcnow
    )
    deleted_at = db.Column(db.DateTime, nullable=True)
    sales = db.relationship("Sale", backref="user", lazy=True)
    sale_reversals = db.relationship("SaleReversal", backref="user", lazy=True)
    audit_logs = db.relationship("AuditLog", backref="user", lazy=True)


class Product(db.Model):
    __tablename__ = "products"
    id = db.Column(db.BigInteger, primary_key=True)
    name = db.Column(db.String(255), nullable=False)
    sku = db.Column(db.String(255), nullable=False)
    description = db.Column(db.Text, nullable=False)
    category = db.Column(db.String(255), nullable=False)
    purchase_price = db.Column(db.Numeric(10, 2), nullable=False)
    selling_price = db.Column(db.Numeric(10, 2), nullable=False)
    quantity = db.Column(db.Integer, nullable=False)
    expiry_date = db.Column(db.DateTime, nullable=False)
    low_stock_threshold = db.Column(db.Integer, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    updated_at = db.Column(
        db.DateTime, nullable=True, default=datetime.utcnow, onupdate=datetime.utcnow
    )
    deleted_at = db.Column(db.DateTime, nullable=True)
    sales_item = db.relationship("SaleItem", backref="product", lazy=True)


class Sale(db.Model):
    __tablename__ = "sales"
    id = db.Column(db.BigInteger, primary_key=True)
    user_id = db.Column(db.BigInteger, db.ForeignKey("users.id"), nullable=True)
    transaction_code = db.Column(db.String(255), nullable=False)
    total_amount = db.Column(db.Numeric(10, 2), nullable=False)
    amount_paid = db.Column(db.Numeric(10, 2), nullable=False)
    change_due = db.Column(db.Numeric(10, 2), nullable=False)
    payment_method = db.Column(db.String(255), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    updated_at = db.Column(db.DateTime, nullable=True, onupdate=datetime.utcnow)
    deleted_at = db.Column(db.DateTime, nullable=True)
    sale_items = db.relationship("SaleItem", backref="sale", lazy=True)
    sale_reversals = db.relationship("SaleReversal", backref="sale", lazy=True)


class SaleItem(db.Model):
    __tablename__ = "sale_items"
    id = db.Column(db.BigInteger, primary_key=True)
    sale_id = db.Column(db.BigInteger, db.ForeignKey("sales.id"), nullable=False)
    product_id = db.Column(db.BigInteger, db.ForeignKey("products.id"), nullable=False)
    quantity_sold = db.Column(db.Integer, nullable=False)
    unit_price = db.Column(db.Numeric(10, 2), nullable=False)
    total_price = db.Column(db.Numeric(10, 2), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    updated_at = db.Column(
        db.DateTime, nullable=False, default=datetime.utcnow, onupdate=datetime.utcnow
    )


class SaleReversal(db.Model):
    __tablename__ = "sale_reversals"
    id = db.Column(db.BigInteger, primary_key=True)
    sale_id = db.Column(db.BigInteger, db.ForeignKey("sales.id"), nullable=True)
    user_id = db.Column(db.BigInteger, db.ForeignKey("users.id"), nullable=True)
    reason = db.Column(db.Text, nullable=True)
    status = db.Column(db.String(255), nullable=False)
    approved_by = db.Column(db.BigInteger, db.ForeignKey("users.id"), nullable=True)
    action_at = db.Column(db.DateTime, nullable=False)
    rejection_reason = db.Column(db.String(1000), nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    updated_at = db.Column(
        db.DateTime, nullable=True, default=datetime.utcnow, onupdate=datetime.utcnow
    )


class Job(db.Model):
    __tablename__ = "jobs"
    id = db.Column(db.BigInteger, primary_key=True)
    queue = db.Column(db.String(255), nullable=False)
    payload = db.Column(db.String(255), nullable=False)
    attempts = db.Column(db.SmallInteger, nullable=False, default=0)
    reserved_at = db.Column(db.Integer, nullable=False, default=0)
    available_at = db.Column(db.Integer, nullable=False, default=0)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)


class JobBatch(db.Model):
    __tablename__ = "jobs_batches"
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(255), nullable=False)
    total_jobs = db.Column(db.Integer, nullable=False)
    pending_jobs = db.Column(db.Integer, nullable=False, default=0)
    failed_jobs = db.Column(db.Integer, nullable=False, default=0)
    failed_jobs_id = db.Column(db.Integer, nullable=False)
    options = db.Column(db.String(255), nullable=False)
    cancelled_at = db.Column(db.DateTime, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    finished_at = db.Column(db.DateTime, nullable=False)


class FailedJob(db.Model):
    __tablename__ = "failed_jobs"
    id = db.Column(db.BigInteger, primary_key=True)
    uuid = db.Column(db.String(255), nullable=False)
    connection = db.Column(db.String(1000), nullable=False)
    queue = db.Column(db.String(1000), nullable=False)
    payload = db.Column(db.String(1000), nullable=False)
    execption = db.Column(db.String(1000), nullable=False)
    failed_at = db.Column(db.DateTime, nullable=False)


class Migration(db.Model):
    __tablename__ = "migrations"
    id = db.Column(db.Integer, primary_key=True)
    migration = db.Column(db.String(255), primary_key=True)
    batch = db.Column(db.Integer, nullable=False)


class Session(db.Model):
    __tablename__ = "sessions"
    id = db.Column(db.String(255), primary_key=True)
    user_id = db.Column(db.BigInteger, nullable=False)
    ip_address = db.Column(db.String(45), nullable=False)
    user_agent = db.Column(db.String(1000), nullable=False)
    payload = db.Column(db.Text, nullable=False)
    last_activity = db.Column(db.Integer, nullable=False)


class PersonalAccessToken(db.Model):
    __tablename__ = "personal_access_token"
    id = db.Column(db.BigInteger, primary_key=True)
    tokenable_type = db.Column(db.String(255), nullable=False)
    tokenable_id = db.Column(db.BigInteger, nullable=False)
    name = db.Column(db.String(255), nullable=False)
    token = db.Column(db.String(255), nullable=False)
    abilities = db.Column(db.String(1000), nullable=False)
    last_used = db.Column(db.DateTime, nullable=False)
    expires_at = db.Column(db.DateTime, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    updated_at = db.Column(
        db.DateTime, nullable=True, default=datetime.utcnow, onupdate=datetime.utcnow
    )


class AuditLog(db.Model):
    __tablename__ = "audit_logs"
    id = db.Column(db.BigInteger, primary_key=True)
    user_id = db.Column(db.BigInteger, db.ForeignKey("users.id"), nullable=True)
    action = db.Column(db.String(255), nullable=False)
    model_type = db.Column(db.String(255), nullable=False)
    model_id = db.Column(db.BigInteger, nullable=False)
    odd_values = db.Column(db.String(1000), nullable=False)
    new_values = db.Column(db.String(1000), nullable=False)
    ip_address = db.Column(db.String(45), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    updated_at = db.Column(
        db.DateTime, nullable=True, default=datetime.utcnow, onupdate=datetime.utcnow
    )


class Cache(db.Model):
    __tablename__ = "cache"
    key = db.Column(db.String(255), primary_key=True)
    value = db.Column(db.String(100), nullable=False)
    expiration = db.Column(db.Integer, nullable=False)


class CacheLock(db.Model):
    __tablename__ = "cache_locks"
    key = db.Column(db.String(255), primary_key=True)
    owner = db.Column(db.String(100), nullable=False)
    expiration = db.Column(db.Integer, nullable=False)


@app.route("/")
def index():
    return "<h1>DATABASE CREATED</h1>"


if __name__ == "__main__":
    with app.app_context():
        db.create_all()
    app.run(debug=True)
