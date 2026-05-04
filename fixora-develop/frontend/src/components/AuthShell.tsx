import type { ReactNode } from "react";

type Benefit = {
  text: string;
};

type AuthShellProps = {
  leftTitle: string;
  leftDescription: string;
  benefits: Benefit[];
  children: ReactNode;
};

export default function AuthShell({
  leftTitle,
  leftDescription,
  benefits,
  children,
}: AuthShellProps) {
  return (
    <main className="auth-shell">
      <section className="auth-left">
        <div className="auth-left-content">
          <h2>{leftTitle}</h2>
          <p>{leftDescription}</p>
          <ul className="auth-benefits">
            {benefits.map((item) => (
              <li key={item.text}>
                <span className="auth-benefit-icon" aria-hidden="true">
                  ✓
                </span>
                <span>{item.text}</span>
              </li>
            ))}
          </ul>
        </div>
      </section>
      <section className="auth-right">{children}</section>
    </main>
  );
}
