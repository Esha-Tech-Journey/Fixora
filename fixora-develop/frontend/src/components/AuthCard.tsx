import type { ReactNode } from "react";
import LogoMark from "./LogoMark";

type AuthCardProps = {
  title: string;
  subtitle: string;
  tagline: string;
  children: ReactNode;
};

export default function AuthCard({ title, subtitle, tagline, children }: AuthCardProps) {
  return (
    <div className="auth-card">
      <header className="auth-brand">
        <LogoMark className="logo-mark" />
        <h1>{title}</h1>
        <p>{subtitle}</p>
        <span className="auth-tagline">{tagline}</span>
      </header>
      {children}
    </div>
  );
}
