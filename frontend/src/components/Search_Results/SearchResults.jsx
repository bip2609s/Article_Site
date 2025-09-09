import { useState, useEffect } from "react";
import { useSearchParams } from "react-router-dom";
import ArticleCard from "../ArticleCard";
import "./SearchResults.css";


function SearchResults() {
  const [searchParams] = useSearchParams();
  const query = searchParams.get("query") || "";
  const author = searchParams.get("author") || ""; // Новый параметр
  const [articles, setArticles] = useState([]);
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState(null);

  const handleDeleteArticle = (deletedId) => {
    setArticles(prev => prev.filter(article => article.id !== deletedId));
  };

  useEffect(() => {
    if (!query && !author) return; // Не выполняем запрос без параметров

    const controller = new AbortController();

    const fetchArticles = async () => {
      setIsLoading(true);
      setError(null);

      try {
        // Формируем URL в зависимости от параметров
        let apiUrl = 'http://localhost:8081/api/articles?';
        
        if (query) {
          apiUrl += `query=${encodeURIComponent(query)}`;
        }
        
        if (author) {
          apiUrl += `${query ? '&' : ''}author=${encodeURIComponent(author)}`;
        }

        const response = await fetch(apiUrl, {
          signal: controller.signal
        });

        if (!response.ok) {
          throw new Error(`Ошибка HTTP: ${response.status}`);
        }

        const data = await response.json();
        setArticles(data);
      } catch (err) {
        if (err.name !== 'AbortError') {
          setError(err.message);
          console.error('Ошибка загрузки:', err);
        }
      } finally {
        setIsLoading(false);
      }
    };

    fetchArticles();

    return () => controller.abort();
  }, [query, author]); // Добавляем author в зависимости

  if (isLoading) return <div>Загрузка...</div>;
  if (error) return <div>Ошибка: {error}</div>;

  return (
    <div className="search-results">
      <h2>
        {author 
          ? `Статьи автора: "${author}"` 
          : `Результаты поиска: "${query}"`
        }
      </h2>
      {Array.isArray(articles) && articles.length > 0 ? (
        articles.map((article) => (
          <ArticleCard 
            key={article.id} 
            article={article} 
            onDelete={handleDeleteArticle} 
          />
        ))
      ) : (
        <div>Подходящего контента не найдено</div>
      )}
    </div>
  );
}

export default SearchResults;