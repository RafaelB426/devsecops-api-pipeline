from alembic import command


def test_migrations_match_models(alembic_config):
    # Raises if the models have changed without a matching migration.
    command.check(alembic_config)
