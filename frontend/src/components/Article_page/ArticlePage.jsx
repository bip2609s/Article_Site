import { useParams } from "react-router-dom";
import { useEffect, useState } from "react";
import "./ArticlePage.css";

function ArticlePage() {
  const { id } = useParams();
  const [article, setArticle] = useState(null);
  const [comments, setComments] = useState([]);
  const [newComment, setNewComment] = useState("");
  const [isLoggedIn, setIsLoggedIn] = useState(false);
  const [currentUser, setCurrentUser] = useState(null);
  const [backendUrl] = useState("http://localhost:8081");
  const [debugData, setDebugData] = useState(null); // Для отладки

  // Проверка авторизации
  useEffect(() => {
    fetch(`${backendUrl}/api/me`, {
      credentials: "include"
    })
    .then(res => res.json())
    .then(data => {
      setIsLoggedIn(data.message);
      setCurrentUser(data.username || null);
    });
  }, [backendUrl]);

  // Загрузка статьи
  useEffect(() => {
    fetch(`${backendUrl}/api/articles/${id}`)
      .then(res => res.json())
      .then(data => {
        // 1. Обработка изображений
        let images = [];
        
        // 2. Парсинг JSON-строки, если нужно
        if (data.images) {
          try {
            // Если это строка, парсим как JSON
            if (typeof data.images === 'string') {
              images = JSON.parse(data.images);
            } 
            // Если это объект, оборачиваем в массив
            else if (!Array.isArray(data.images)) {
              images = [data.images];
            } 
            // Если массив, используем как есть
            else {
              images = data.images;
            }
          } catch (e) {
            console.error('Ошибка парсинга изображений:', e);
            images = [];
          }
        }

        // 3. Валидация каждого изображения
        const validImages = images.filter(img => {
          if (!img || !img.path) {
            console.warn('Некорректные данные изображения:', img);
            return false;
          }
          return true;
        });

        // 4. Добавляем уникальные ключи, если их нет
        const processedImages = validImages.map(img => ({
          ...img,
          id: img.id || Math.random().toString(36).substr(2, 9)
        }));

        setArticle({...data, images: processedImages});
      })
      .catch(error => {
        console.error("Error loading article:", error);
        setArticle({...data, images: []});
      });
  }, [id, backendUrl]);

  // Загрузка комментариев
  useEffect(() => {
    fetch(`${backendUrl}/api/comments/${id}`, {
      method: "GET",
      headers: {
        "Content-Type": "application/json"
      }
    })
    .then(res => {
      if (!res.ok) {
        throw new Error("Ошибка загрузки комментариев");
      }
      return res.json();
    })
    .then(data => {
      setComments(Array.isArray(data) ? data : []);
    })
    .catch(err => {
      console.error(err);
      setComments([]);
    });
  }, [id, backendUrl]);

  // Добавление комментария
  const handleAddComment = async () => {
    if (!newComment.trim()) return;

    try {
      const response = await fetch(`${backendUrl}/api/comments`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json"
        },
        body: JSON.stringify({ article_id: parseInt(id), content: newComment }),
        credentials: "include"
      });

      if (response.ok) {
        const addedComment = await response.json();
        setComments([...comments, addedComment]);
        setNewComment("");
      } else {
        const error = await response.json();
        alert(error.detail || "Ошибка при добавлении комментария");
      }
    } catch (error) {
      alert("Ошибка соединения с сервером");
    }
  };

  // Удаление комментария
  const handleDeleteComment = async (commentId) => {
    try {
      const response = await fetch(`${backendUrl}/api/comments/${commentId}`, {
        method: "DELETE",
        credentials: "include"
      });

      if (response.ok) {
        setComments(comments.filter(comment => comment.id !== commentId));
      } else {
        const error = await response.json();
        alert(error.detail || "Ошибка при удалении комментария");
      }
    } catch (error) {
      alert("Ошибка соединения с сервером");
    }
  };

  if (!article) return <p>Загрузка...</p>;

  // Отладочный вывод
  if (debugData) {
    console.log("Debug article data:", debugData);
    console.log("Debug images:", debugData.images);
  }

  return (
    <div className="article-page">
      <h1 className="article-title">{article.title}</h1>
      <div className="article-content" style={{ whiteSpace: "pre-line" }}>
        {article.content}
      </div>

      {/* Блок с изображениями */}
      {article.images.length > 0 ? (
        <div className="article-images">
          <h3>Прикрепленные изображения</h3>
          <div className="images-grid">
            {article.images.map((image) => (
              <div key={image.id} className="image-container">
                <img 
                  src={`${backendUrl}/static/uploads/${image.path}`}
                  alt={`Изображение для статьи "${article.title}"`}
                  className="article-image"
                  onError={(e) => {
                    console.error(`Ошибка загрузки изображения: ${image.path}`);
                    // e.target.src = '/path/to/placeholder.jpg'; // Резервное изображение
                  }}
                />
              </div>
            ))}
          </div>
        </div>
      ) : (
        <p>Нет прикрепленных изображений</p>
      )}

      {/* Форма комментария */}
      {isLoggedIn ? (
        <div className="comment-form">
          <textarea
            value={newComment}
            onChange={(e) => setNewComment(e.target.value)}
            placeholder="Оставьте свой комментарий..."
            className="comment-input"
          />
          <button onClick={handleAddComment} className="submit-button">
            Отправить
          </button>
        </div>
      ) : (
        <p>Войдите, чтобы оставить комментарий</p>
      )}

      {/* Список комментариев */}
      <div className="comments-section">
        <h3>Комментарии ({comments.length})</h3>
        {comments.length === 0 ? (
          <p>Нет комментариев</p>
        ) : (
          comments.map((comment) => (
            <div key={comment.id} className="comment">
              <div className="comment-header">
                <div className="comment-author">
                  <strong>{comment.username}</strong>
                </div>
                <div className="comment-date">
                  <small>{new Date(comment.created_at).toLocaleString()}</small>
                </div>
              </div>
              <p>{comment.content}</p>
              {isLoggedIn && currentUser && comment.username === currentUser && (
                <button 
                  onClick={() => handleDeleteComment(comment.id)}
                  className="delete-button"
                >
                  Удалить
                </button>
              )}
            </div>
          ))
        )}
      </div>
    </div>
  );
}

export default ArticlePage;