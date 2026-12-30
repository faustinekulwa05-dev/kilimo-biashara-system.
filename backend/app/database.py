import os
import mysql.connector
from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

load_dotenv()

def get_db_connection():
    try:
        connection = mysql.connector.connect(
            host=os.getenv("DB_HOST", "127.0.0.1"),
            user=os.getenv("DB_USER", "root"),
            password=os.getenv("DB_PASSWORD", ""),
            database=os.getenv("DB_NAME", "kilimo_biashara_db"),
            port=int(os.getenv("DB_PORT", 3306)),
            use_pure=True  # Hii inalazimisha TCP/IP badala ya named pipe
        )
        return connection
    except mysql.connector.Error as err:
        print(f"Hitilafu ya Kuunganisha Database: {err}")
        return None
   
    