"""Use PyMySQL as the MySQL driver (instead of mysqlclient)."""
import pymysql

# Django checks the version of the MySQLdb module it talks to. PyMySQL
# reports its own (lower) version, so we declare compatibility explicitly.
pymysql.version_info = (2, 2, 1, "final", 0)
pymysql.install_as_MySQLdb()
