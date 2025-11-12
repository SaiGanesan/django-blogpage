import { Link } from "react-router-dom";
import api from "../services/api";
import { useState } from "react";
import "../styles/PostCard.css";

export default function PostCard({ post }) {
  const [likes, setLikes] = useState(post.likes_count || 0);
  const [liked, setLiked] = useState(false);

  const handleLike = async () => {
    try {
      await api.post(`posts/${post.id}/like/`);
      setLiked(!liked);
      setLikes((prev) => (liked ? prev - 1 : prev + 1));
    } catch (err) {
      console.error("Error liking post:", err);
    }
  };

  return (
    <div className="post-card">
      <div className="post-header">
        <h2 className="post-title">{post.title}</h2>
        <p className="post-meta">
          <span>By {post.author}</span> • <span>{post.reading_time}</span>
        </p>
      </div>

      <p className="post-excerpt">
        {post.content.length > 120
          ? post.content.substring(0, 120) + "..."
          : post.content}
      </p>

      <div className="post-footer">
        <button
          onClick={handleLike}
          className={`like-btn ${liked ? "liked" : ""}`}
        >
          ❤️ {likes}
        </button>
        <Link to={`/post/${post.id}`} className="read-more-btn">
          Read More →
        </Link>
      </div>
    </div>
  );
}
