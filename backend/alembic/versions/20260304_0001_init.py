from alembic import op
import sqlalchemy as sa

revision = "20260304_0001"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "patient_reports",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("patient_id", sa.String(length=64), nullable=False),
        sa.Column("source_file", sa.String(length=255), nullable=False),
        sa.Column("extracted_text", sa.Text(), nullable=False),
        sa.Column("structured_entities", sa.JSON(), nullable=False),
        sa.Column("abnormal_findings", sa.JSON(), nullable=False),
        sa.Column("prediction", sa.JSON(), nullable=False),
        sa.Column("summary", sa.Text(), nullable=False),
        sa.Column("created_at", sa.DateTime(), nullable=False),
    )
    op.create_index("ix_patient_reports_id", "patient_reports", ["id"], unique=False)
    op.create_index("ix_patient_reports_patient_id", "patient_reports", ["patient_id"], unique=False)

    op.create_table(
        "patient_trends",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("patient_id", sa.String(length=64), nullable=False),
        sa.Column("biomarker", sa.String(length=64), nullable=False),
        sa.Column("value", sa.Float(), nullable=False),
        sa.Column("unit", sa.String(length=32), nullable=False),
        sa.Column("observed_at", sa.DateTime(), nullable=False),
    )
    op.create_index("ix_patient_trends_id", "patient_trends", ["id"], unique=False)
    op.create_index("ix_patient_trends_patient_id", "patient_trends", ["patient_id"], unique=False)


def downgrade() -> None:
    op.drop_index("ix_patient_trends_patient_id", table_name="patient_trends")
    op.drop_index("ix_patient_trends_id", table_name="patient_trends")
    op.drop_table("patient_trends")

    op.drop_index("ix_patient_reports_patient_id", table_name="patient_reports")
    op.drop_index("ix_patient_reports_id", table_name="patient_reports")
    op.drop_table("patient_reports")
