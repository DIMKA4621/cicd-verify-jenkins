"""normalize artists

Revision ID: 2
Revises: 1
Create Date: 2026-11-12 12:00:00

"""

import sqlalchemy as sa
import sqlmodel
from alembic import op

revision = "2"
down_revision = "1"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "artist",
        sa.Column("name", sqlmodel.sql.sqltypes.AutoString(), nullable=False),
        sa.Column("id", sa.Integer(), nullable=False),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("name"),
    )
    op.add_column("song", sa.Column("artist_id", sa.Integer(), nullable=True))
    op.add_column("song", sa.Column("description", sa.Text(), nullable=True))

    op.execute("INSERT INTO artist (name) SELECT DISTINCT artist FROM song")
    op.execute("UPDATE song AS s SET artist_id = a.id FROM artist AS a WHERE a.name = s.artist")

    op.alter_column("song", "artist_id", nullable=False)
    op.create_foreign_key(
        "song_artist_id_fkey", "song", "artist", ["artist_id"], ["id"], ondelete="RESTRICT"
    )
    op.drop_column("song", "artist")


def downgrade() -> None:
    op.add_column("song", sa.Column("artist", sqlmodel.sql.sqltypes.AutoString(), nullable=True))
    op.execute("UPDATE song AS s SET artist = a.name FROM artist AS a WHERE a.id = s.artist_id")
    op.alter_column("song", "artist", nullable=False)

    op.drop_constraint("song_artist_id_fkey", "song", type_="foreignkey")
    op.drop_column("song", "artist_id")
    op.drop_column("song", "description")
    op.drop_table("artist")
