import { Link } from "react-router-dom";

const NotFoundPage = () => {
  return (
    <div className="flex min-h-screen flex-col items-center justify-center gap-4 text-center">
      <p className="text-sm uppercase tracking-[0.3em] text-slate-500">404</p>
      <h1 className="font-display text-3xl text-white">This page drifted off-map.</h1>
      <Link className="text-teal" to="/">
        Return to dashboard
      </Link>
    </div>
  );
};

export default NotFoundPage;
