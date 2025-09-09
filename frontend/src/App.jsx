import { BrowserRouter, Routes, Route } from "react-router-dom";
import Header from "./components/Header/Header";
import SearchResults from "./components/Search_Results/SearchResults";
import ArticlePage from "./components/Article_page/ArticlePage";
import BaseBlockOne from "./components/BaseBlockOne";
import Writing_Block from "./components/Writing_Block/Writing_Block";
import SearchField from "./components/Search_field";
import Author_articles from "./components/Author_articles/Author_articles";
import { useEffect, useState } from "react";

// Компонент главной страницы
function Home() {
  const [isLoggedIn, setIsLoggedIn] = useState(false);
  const [backendUrl] = useState("http://localhost:8081");
  const ways = [
    { title: "Добро пожаловать в Diamond Storage!", description: "Свободное, нецензурируемое хранилище статей" }
  ];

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

  return (
    <main>
      <section>
        <ul>
          <BaseBlockOne title={ways[0].title} description={ways[0].description} />
        </ul>
      </section>
      <section>
        <ul>
          <SearchField />
        </ul>
      </section>
      <section>
        <ul>
          <Writing_Block />
        </ul>
      </section>
      <section>
        {isLoggedIn ? (
          <ul>
            <Author_articles />
          </ul>
          ) : (
          <p></p>
        )}
      </section>
    </main>
  );
}

function App() {
  return (
    <BrowserRouter>
      <div>
        <Header />  {/* Заголовок отображается на всех страницах */}
        <Routes>
          <Route path="/" element={<Home />} />  {/* Главная страница */}
          <Route path="/search" element={<SearchResults />} />  {/* Результаты поиска */}
          <Route path="/article/:id" element={<ArticlePage />} />  {/* Полная статья */}
        </Routes>
      </div>
    </BrowserRouter>
  );
}

export default App;