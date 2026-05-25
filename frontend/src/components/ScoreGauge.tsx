interface Props {
  score: number;
  size?: "sm" | "lg";
}

export default function ScoreGauge({ score, size = "lg" }: Props) {
  const color = score >= 80 ? "#2f9e44" : score >= 60 ? "#f59f00" : "#e03131";
  const r = size === "lg" ? 56 : 32;
  const cx = size === "lg" ? 64 : 36;
  const cy = size === "lg" ? 64 : 36;
  const strokeWidth = size === "lg" ? 10 : 6;
  const circumference = 2 * Math.PI * r;
  const offset = circumference - (score / 100) * circumference;
  const svgSize = size === "lg" ? 128 : 72;
  const fontSize = size === "lg" ? "text-2xl" : "text-sm";

  return (
    <div className="relative inline-flex items-center justify-center">
      <svg width={svgSize} height={svgSize} style={{ transform: "rotate(-90deg)" }}>
        <circle cx={cx} cy={cy} r={r} fill="none" stroke="#e9ecef" strokeWidth={strokeWidth} className="dark:stroke-gray-800" />
        <circle
          cx={cx} cy={cy} r={r} fill="none"
          stroke={color} strokeWidth={strokeWidth}
          strokeDasharray={circumference}
          strokeDashoffset={offset}
          strokeLinecap="round"
          style={{ transition: "stroke-dashoffset 0.8s ease" }}
        />
      </svg>
      <div className={`absolute font-bold ${fontSize}`} style={{ color }}>
        {Math.round(score)}
      </div>
    </div>
  );
}
