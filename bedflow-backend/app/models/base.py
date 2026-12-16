from sqlalchemy import DateTime
from sqlalchemy.dialects import mysql

Timestamp = DateTime().with_variant(mysql.DATETIME(fsp=6), "mysql")