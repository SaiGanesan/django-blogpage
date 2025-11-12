import { useEffect, useState } from "react";
import api from "../services/api";
import { Link } from "react-router-dom";
import "../styles/Home.css";

export default function Home() {
  const [posts, setPosts] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const fetchPosts = async () => {
      try {
        const res = await api.get("posts/");
        setPosts(res.data.posts || []);
      } catch (err) {
        console.error("Error fetching posts:", err);
      } finally {
        setLoading(false);
      }
    };
    fetchPosts();
  }, []);

  if (loading) return <p className="loading">Loading posts...</p>;

  return (
    <div className="home-container">
      <h1 className="home-title">Latest Blog Posts</h1>

      {posts.length === 0 ? (
        <p className="no-posts">No posts yet. Create one to get started!</p>
      ) : (
        <div className="posts-grid">
          {posts.map((p) => (
            <div key={p.id} className="post-card">
              <h2 className="post-title">{p.title}</h2>

              <div className="post-meta">
                <span>By <strong>{p.author}</strong></span>
                <span>• {p.reading_time}</span>
              </div>

              <p className="post-snippet">
                {p.content.length > 150
                  ? `${p.content.slice(0, 150)}...`
                  : p.content}
              </p>

              <div className="post-footer">
                <div className="stats">
                  <span>👁️ {p.view_count}</span>
                  <span>❤️ {p.like_count}</span>
                </div>
                <Link to={`/post/${p.id}`} className="read-more">
                  Read More →
                </Link>
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
