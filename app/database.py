import psycopg2
from psycopg2.extras import RealDictCursor
from typing import Dict, Any, Optional
from app.config import settings


class DatabaseManager:
    def __init__(self):
        self.connection_params = {
            "host": settings.DB_HOST,
            "port": settings.DB_PORT,
            "user": settings.DB_LOGIN,
            "password": settings.DB_PASS,
            "database": settings.DB_NAME,
            "cursor_factory": RealDictCursor
        }

    def get_connection(self):
        return psycopg2.connect(**self.connection_params)

    def add_pereval(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Добавляет новый перевал в базу данных
        """
        conn = self.get_connection()
        try:
            with conn.cursor() as cursor:
                # 1. Добавляем или получаем пользователя
                user_data = data['user']
                cursor.execute("""
                    INSERT INTO users (email, fam, name, otc, phone)
                    VALUES (%s, %s, %s, %s, %s)
                    ON CONFLICT (email) DO UPDATE SET
                        fam = EXCLUDED.fam,
                        name = EXCLUDED.name,
                        otc = EXCLUDED.otc,
                        phone = EXCLUDED.phone
                    RETURNING id
                """, (
                    user_data['email'],
                    user_data['fam'],
                    user_data['name'],
                    user_data.get('otc', ''),
                    user_data['phone']
                ))
                user_id = cursor.fetchone()['id']

                # 2. Добавляем перевал
                cursor.execute("""
                    INSERT INTO pereval_added (raw_data, images, status, user_id)
                    VALUES (%s, %s, 'new', %s)
                    RETURNING id
                """, (data, data.get('images', []), user_id))
                pereval_id = cursor.fetchone()['id']

                # 3. Добавляем координаты
                coords_data = data['coords']
                cursor.execute("""
                    INSERT INTO coords (pereval_id, latitude, longitude, height)
                    VALUES (%s, %s, %s, %s)
                """, (
                    pereval_id,
                    float(coords_data['latitude']),
                    float(coords_data['longitude']),
                    int(coords_data['height'])
                ))

                # 4. Добавляем уровни сложности
                level_data = data['level']
                cursor.execute("""
                    INSERT INTO levels (pereval_id, winter, summer, autumn, spring)
                    VALUES (%s, %s, %s, %s, %s)
                """, (
                    pereval_id,
                    level_data.get('winter', ''),
                    level_data.get('summer', ''),
                    level_data.get('autumn', ''),
                    level_data.get('spring', '')
                ))

                # 5. Добавляем изображения (если есть)
                images = data.get('images', [])
                for img in images:
                    # В реальном приложении нужно декодировать base64
                    img_data = img.get('data', '')
                    cursor.execute("""
                        INSERT INTO pereval_images (pereval_id, img, title)
                        VALUES (%s, %s, %s)
                    """, (pereval_id, img_data, img.get('title', '')))

                conn.commit()
                return {'status': 200, 'message': None, 'id': pereval_id}

        except Exception as e:
            conn.rollback()
            return {'status': 500, 'message': f'Ошибка базы данных: {str(e)}', 'id': None}
        finally:
            conn.close()

    def validate_data(self, data: Dict[str, Any]) -> bool:
        """
        Проверяет обязательные поля в данных
        """
        required_fields = ['beauty_title', 'title', 'add_time', 'user', 'coords', 'level']

        for field in required_fields:
            if field not in data:
                return False

        # Проверяем обязательные поля пользователя
        user_required = ['email', 'fam', 'name', 'phone']
        for field in user_required:
            if field not in data['user']:
                return False

        # Проверяем обязательные поля координат
        coords_required = ['latitude', 'longitude', 'height']
        for field in coords_required:
            if field not in data['coords']:
                return False

        return True