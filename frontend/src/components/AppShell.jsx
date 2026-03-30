import { Outlet } from "react-router-dom";
import Sidebar from "./Sidebar";

const AppShell = () => {
  return (
    <div className="min-h-screen px-4 py-6 md:px-8 lg:px-12">
      <div className="grid gap-6 lg:grid-cols-[260px_1fr]">
        <Sidebar />
        <main className="flex flex-col gap-6">
          <Outlet />
        </main>
      </div>
    </div>
  );
};

export default AppShell;
