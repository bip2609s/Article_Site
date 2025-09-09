// Home.jsx
import BaseBlockOne from "./BaseBlockOne";
import Writing_Block from "./Writing_Block/Writing_Block";
import SearchField from "./SearchField";

const ways = [
  { title: "Быстрая навигация", description: "Описание блока" }
];

function Home() {
  return (
    <>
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
    </>
  );
}

export default Home;