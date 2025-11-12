import { useEffect, useState, useRef } from "react";
import { useParams } from "react-router-dom";
import api from "../services/api";
import "../styles/PostDetail.css";

export default function PostDetail() {
  const { id } = useParams();
  const [post, setPost] = useState(null);
  const [comments, setComments] = useState([]);
  const [newComment, setNewComment] = useState("");
  const [liked, setLiked] = useState(false);
  const [likes, setLikes] = useState(0);
  const [error, setError] = useState("");

  // ✅ Prevent double API fetch in development Strict Mode
  const hasFetched = useRef(false);

  useEffect(() => {
    if (hasFetched.current) return; // block second run
    hasFetched.current = true;

    const fetchPost = async () => {
      try {
        const res = await api.get(`posts/${id}/`);
        console.log("Post API response:", res.data);

        const postData = res.data.post || res.data;
        setPost(postData);
        setLikes(postData.like_count || 0);
      } catch (err) {
        console.error("Error fetching post:", err);
        setError("Failed to load post details.");
      }
    };

    const fetchComments = async () => {
      try {
        const res = await api.get(`posts/${id}/comments/`);
        setComments(res.data.comments || []);
      } catch (err) {
        console.error("Error fetching comments:", err);
      }
    };

    fetchPost();
    fetchComments();
  }, [id]);

  // Handle like
  const handleLike = async () => {
    try {
      const token = localStorage.getItem("token");
      await api.post(
        `posts/${id}/like/`,
        {},
        { headers: { Authorization: `Bearer ${token}` } }
      );
      setLiked((prev) => !prev);
      setLikes((prev) => (liked ? prev - 1 : prev + 1));
    } catch (err) {
      console.error("Error liking post:", err);
    }
  };

  // Handle comment submit
  const handleComment = async (e) => {
    e.preventDefault();
    if (!newComment.trim()) return;

    try {
      const token = localStorage.getItem("token");
      await api.post(
        `posts/${id}/comments/add/`,
        { text: newComment },
        { headers: { Authorization: `Bearer ${token}` } }
      );

      setComments((prev) => [
        ...prev,
        { user: "You", text: newComment, created_at: new Date().toISOString() },
      ]);

      setNewComment("");
    } catch (err) {
      console.error("Error adding comment:", err);
      setError("Failed to add comment. Please try again.");
    }
  };

  if (error) return <p className="error">{error}</p>;
  if (!post) return <p className="loading">Loading post...</p>;

  return (
    <div className="post-detail-container">
      <div className="post-detail-card">
        <h1 className="post-title">{post.title || "Untitled Post"}</h1>
        <p className="post-meta">
          By <strong>{post.author || "Unknown"}</strong> •{" "}
          {post.reading_time || "Few mins read"}
        </p>

        <div className="post-content">
          {post.content || "No content available."}
        </div>

        <div className="post-actions">
          <button
            onClick={handleLike}
            className={`like-btn ${liked ? "liked" : ""}`}
          >
            ❤️ {likes}
          </button>
          <span className="views">
            👁️ {post.view_count || 0}
          </span>
        </div>
      </div>

      <div className="comments-section">
        <h2>Comments ({comments.length})</h2>

        <div className="comments-list">
          {comments.length === 0 ? (
            <p className="no-comments">No comments yet. Be the first!</p>
          ) : (
            comments.map((c, i) => (
              <div key={i} className="comment">
                <p className="comment-author">{c.user || "Anonymous"}</p>
                <p className="comment-content">{c.text}</p>
              </div>
            ))
          )}
        </div>

        <form className="comment-form" onSubmit={handleComment}>
          <textarea
            value={newComment}
            onChange={(e) => setNewComment(e.target.value)}
            placeholder="Write a comment..."
          />
          <button type="submit">Post Comment</button>
        </form>
      </div>
    </div>
  );
}
