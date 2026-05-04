import { useId } from "react";

type LogoMarkProps = {
  size?: number;
  className?: string;
};

export default function LogoMark({ size = 78, className }: LogoMarkProps) {
  const gradientId = useId();
  return (
    <svg
      className={className}
      width={size}
      height={size}
      viewBox="0 0 80 80"
      aria-hidden="true"
    >
      <defs>
        <linearGradient id={gradientId} x1="0" y1="0" x2="1" y2="1">
          <stop offset="0%" stopColor="#f28c28" />
          <stop offset="100%" stopColor="#f7c66a" />
        </linearGradient>
      </defs>
      <circle className="ring" cx="40" cy="40" r="24" stroke={`url(#${gradientId})`} />
      <path
        className="orbit"
        d="M12 45c6 16 22 25 39 22 11-2 20-9 25-18"
      />
      <path
        className="orbit"
        d="M20 26c8-12 24-17 38-12 10 3 18 12 20 22"
      />
      <circle className="dot" cx="62" cy="22" r="4" />
    </svg>
  );
}
