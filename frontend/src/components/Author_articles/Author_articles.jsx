import { useState, useEffect } from "react";
import { useNavigate } from "react-router-dom";
import Button from "../Button/Button";
import BaseBlockOne from "../BaseBlockOne";
import './Author_articles.css';

export default function Author_articles() {
  const [currentUser, setCurrentUser] = useState(null);
  const [isLoading, setIsLoading] = useState(true);
  const navigate = useNavigate();

  useEffect(() => {
    // Функция для получения информации о текущем пользователе
    const fetchCurrentUser = async () => {
      try {
        const response = await fetch('/api/me');
        const data = await response.json();
        
        if (data.message) {
          setCurrentUser(data);
        }
      } catch (error) {
        console.error('Ошибка при получении пользователя:', error);
      } finally {
        setIsLoading(false);
      }
    };

    fetchCurrentUser();
  }, []);

  const handleFind = () => {
    if (currentUser) {
      // Используем username для поиска статей
      navigate(`/search?author=${encodeURIComponent(currentUser.username)}`);
    } else {
      // Перенаправление на страницу входа, если пользователь не авторизован
      navigate('/login');
    }
  };

  return (
    <div className="author-articles-container">
    <BaseBlockOne
      title={"Отслеживайте и редактируйте свои статьи"}
      description={
        <Button 
          text={isLoading ? "Загрузка..." : "Мои статьи"} 
          onClick={handleFind} 
          disabled={isLoading}
        />
      }
    />
    </div>
  );
}