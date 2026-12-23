"""question notes (private per-user notes on questions)

Revision ID: 0003
Revises: 0002
Create Date: 2026-12-23
"""
from alembic import op
import sqlalchemy as sa


revision = '0003'
down_revision = '0002'
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table('question_notes',
    sa.Column('id', sa.Integer(), nullable=False),
    sa.Column('user_id', sa.Integer(), nullable=False),
    sa.Column('question_id', sa.Integer(), nullable=False),
    sa.Column('text', sa.Text(), nullable=False),
    sa.Column('created_at', sa.DateTime(), nullable=False),
    sa.Column('updated_at', sa.DateTime(), nullable=False),
    sa.ForeignKeyConstraint(['question_id'], ['questions.id'], ),
    sa.ForeignKeyConstraint(['user_id'], ['users.id'], ),
    sa.PrimaryKeyConstraint('id'),
    sa.UniqueConstraint('user_id', 'question_id', name='uq_question_notes_user_question')
    )
    with op.batch_alter_table('question_notes', schema=None) as batch_op:
        batch_op.create_index(batch_op.f('ix_question_notes_user_id'), ['user_id'], unique=False)
        batch_op.create_index(batch_op.f('ix_question_notes_question_id'), ['question_id'], unique=False)


def downgrade() -> None:
    with op.batch_alter_table('question_notes', schema=None) as batch_op:
        batch_op.drop_index(batch_op.f('ix_question_notes_question_id'))
        batch_op.drop_index(batch_op.f('ix_question_notes_user_id'))

    op.drop_table('question_notes')
