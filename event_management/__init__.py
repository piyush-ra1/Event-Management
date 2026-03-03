try:
    import pymysql

    pymysql.install_as_MySQLdb()
except Exception:
    # Allow basic tooling (like syntax checkers) to import settings even if DB deps
    # aren't installed yet. Runtime will still require the proper MySQL driver.
    pass

