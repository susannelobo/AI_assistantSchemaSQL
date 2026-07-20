# generate_sample_db.py
import sqlalchemy as sa

def create_demo_db():
    engine = sa.create_engine("sqlite:///sample.db")
    metadata = sa.MetaData()

    # 1. Users Table
    sa.Table(
        'users', metadata,
        sa.Column('user_id', sa.Integer, primary_key=True),
        sa.Column('email', sa.String, nullable=False, unique=True),
        sa.Column('created_at', sa.DateTime, server_default=sa.text("CURRENT_TIMESTAMP")),
        sa.Column('status', sa.String, default='active')
    )

    # 2. Orders Table
    sa.Table(
        'orders', metadata,
        sa.Column('order_id', sa.Integer, primary_key=True),
        sa.Column('user_id', sa.Integer, sa.ForeignKey('users.user_id'), nullable=False),
        sa.Column('order_date', sa.DateTime, server_default=sa.text("CURRENT_TIMESTAMP")),
        sa.Column('total_amount', sa.Numeric(10, 2), nullable=False)
    )

    # 3. Order Items Table
    sa.Table(
        'order_items', metadata,
        sa.Column('item_id', sa.Integer, primary_key=True),
        sa.Column('order_id', sa.Integer, sa.ForeignKey('orders.order_id'), nullable=False),
        sa.Column('product_name', sa.String, nullable=False),
        sa.Column('quantity', sa.Integer, nullable=False),
        sa.Column('price_per_unit', sa.Numeric(10, 2), nullable=False)
    )

    metadata.create_all(engine)
    print("✅ 'sample.db' created successfully with mock tables!")

if __name__ == "__main__":
    create_demo_db()