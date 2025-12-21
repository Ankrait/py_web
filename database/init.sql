-- Инициализация базы данных
-- Этот скрипт выполняется при первом запуске контейнера PostgreSQL

-- Расширения
CREATE EXTENSION IF NOT EXISTS "unaccent";
CREATE EXTENSION IF NOT EXISTS "pg_trgm";

-- Создание индексов для полнотекстового поиска
-- Создание функции для полнотекстового поиска на русском
CREATE OR REPLACE FUNCTION russian_search(text) RETURNS tsvector AS $$
BEGIN
    RETURN to_tsvector('russian', unaccent(text));
END;
$$ LANGUAGE plpgsql IMMUTABLE;

-- Создание триггера для автоматического обновления вектора поиска
CREATE OR REPLACE FUNCTION update_book_search_vector()
RETURNS TRIGGER AS $$
BEGIN
    NEW.search_vector = russian_search(NEW.title || ' ' || COALESCE(NEW.description, ''));
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

-- Создание GIN индекса для быстрого поиска
CREATE INDEX IF NOT EXISTS idx_book_search_vector ON books USING GIN (search_vector);

-- Включение логирования медленных запросов (опционально)
ALTER SYSTEM SET log_min_duration_statement = 1000;  -- логировать запросы дольше 1 секунды
SELECT pg_reload_conf();