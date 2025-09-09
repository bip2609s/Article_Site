import { useNavigate } from "react-router-dom";
import { useState, useEffect } from 'react';
import "./ArticleCard.css";
// import { useAuth } from "../context/AuthContext"; // Предполагается, что у вас есть контекст аутентификации

function ArticleCard({ article, onDelete }) {
  const navigate = useNavigate();
  // const { currentUser } = useAuth();
  const [currentUser, setCurrentUser] = useState(null);
  const [isDeleting, setIsDeleting] = useState(false);

  useEffect(() => {
    const fetchUser = async () => {
      try {
        const response = await fetch('http://localhost:8081/api/me', {
          credentials: 'include'
        });
        
        if (response.ok) {
          const data = await response.json();
          setCurrentUser(data);
        }
      } catch (error) {
        console.error('Ошибка получения пользователя:', error);
      }
    };

    fetchUser();
  }, []);

  const handleDelete = async (e) => {
    e.stopPropagation(); // Предотвращаем переход по карточке
    if (!window.confirm("Вы уверены, что хотите удалить статью?")) return;
    
    setIsDeleting(true);
    try {
      const response = await fetch(`http://localhost:8081/api/articles/${article.id}`, {
        method: 'DELETE',
        credentials: 'include' // Важно для отправки кук
      });

      if (!response.ok) {
        throw new Error('Ошибка при удалении статьи');
      }

      // Вызываем колбэк для обновления UI
      if (onDelete) onDelete(article.id);
    } catch (error) {
      console.error('Ошибка:', error);
      alert('Не удалось удалить статью');
    } finally {
      setIsDeleting(false);
    }
  };

  return (
    <div className="article-card" onClick={() => navigate(`/article/${Number(article.id)}`)}>
      <h1>{article.title}</h1>
      <h3>{"Автор статьи: "}{article.author}</h3>
      
      {/* Кнопка удаления только для автора */}
      {currentUser && currentUser.username === article.author && (
        <button 
          className="delete-button"
          onClick={handleDelete}
          disabled={isDeleting}
        >
          {isDeleting ? 'Удаление...' : 'Удалить'}
        </button>
      )}
    </div>
  );
}

export default ArticleCard;