
from sqlalchemy import create_engine, text
import pandas as pd
from utils.slugify import slugify 
import math


def db_safe(value):
    # None stays None
    if value is None:
        return None
    # Catch pandas NaT and NaN
    if pd.isna(value):
        return None
    # Catch float NaN (redundant but safe)
    if isinstance(value, float) and math.isnan(value):
        return None
    return value

def clean_date(value):
    value = db_safe(value)
    if value in ("0000-00-00", "0000-00-00 00:00:00"):
        return None
    return value

def run() :
    
    print('Slugify')
    
    host="localhost"
    user="root"
    password=""
    database="scienceph"
    table="articles"
    
    engine = create_engine(f"mysql+pymysql://{user}:{password}@{host}/{database}")
    
    select_query = f'''
        SELECT * FROM {table}
    ''';
    
    df = pd.read_sql(select_query, engine)
    
    print(df)
    
    insert_query = text(f'''
        INSERT INTO articles (title, alias, description, description_text, section_id, category_id, author, encoded_at,
        encoded_by_id, modified_by_id, modified_at, hits, source_url, region, agency, tags, status, is_publish, record_trail, publish_date,
        is_press_release, trash, is_ojt, created_at, updated_at)
        VALUES 
        (:title, :alias, :description, :description_text, :section_id, :category_id, :author, :encoded_at,
        :encoded_by_id, :modified_by_id, :modified_at, :hits, :source_url, :region, :agency, :tags, :status, :is_publish, :record_trail, :publish_date,
        :is_press_release, :trash, :is_ojt, :created_at, :updated_at)
    ''');
    
    db2 = "science_ph_mock"
    engine2 = create_engine(f"mysql+pymysql://{user}:{password}@{host}/{db2}")
    
    with engine2.begin() as conn:
        for _, row in df.iterrows() :
            conn.execute(insert_query, {
                "title": db_safe(row["title"]),
                "alias": db_safe(row["alias"]),
                "description": db_safe(row["introtext"]),
                "description_text": db_safe(row["content"]),
                "section_id": db_safe(row["section_id"]),
                "category_id": db_safe(row["category_id"]),
                "author": db_safe(row["created_by_alias"]),
                "encoded_at": clean_date(row["created"]),
                "encoded_by_id": db_safe(row["encoded_by_id"]),
                "modified_by_id": db_safe(row["modified_by_id"]),
                "modified_at": clean_date(row["modified"]),
                "hits": db_safe(row["hits"]),
                "source_url": db_safe(row["url"]),
                "region": db_safe(row["region"]),
                "agency": None,
                "tags": db_safe(row["tags"]),
                "status": "publish" if row["is_published"] == 1 else "draft",
                "is_publish": int(row["is_published"]) if not pd.isna(row["is_published"]) else 0,
                "record_trail": db_safe(row["record_trail"]),
                "publish_date": clean_date(row["publish_date"]),
                "is_press_release": int(row["is_press_release"]) if not pd.isna(row["is_press_release"]) else 0,
                "trash": 0,
                "is_ojt": 0,
                "created_at": clean_date(row["created_at"]),
                "updated_at": clean_date(row["updated_at"])
            })

            
        
if __name__ == "__main__":
    run()
    
    
