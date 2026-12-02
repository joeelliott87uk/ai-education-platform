type HomeProps = {
  onNavigate: (page: string) => void;
};

export default function Home({
  onNavigate,
}: HomeProps) {
  const actions = [
    {
      title: "Plan",
      icon: "📋",
      description:
        "Define your scope, architecture and project structure.",
    },
    {
      title: "Engineer",
      icon: "💻",
      description:
        "Bring your project to life with Astra.",
    },
    {
      title: "Deploy",
      icon: "🚀",
      description:
        "Prepare your software for release.",
    },
    {
      title: "Diagnose",
      icon: "🔍",
      description:
        "Investigate problems and resolve bugs.",
    },
    {
      title: "Restore",
      icon: "📂",
      description:
        "Continue an existing project or session.",
    },
  ];

  return (
    <section className="home">
      <h1>What would you like to do today?</h1>

      <p className="home-description">
        Choose how you would like to work.
      </p>

      <div className="action-grid">
        {actions.map((action) => (
          <button
            key={action.title}
            className="action-card"
            type="button"
            onClick={() => onNavigate(action.title)}
          >
            <span className="action-icon">
              {action.icon}
            </span>

            <h2>{action.title}</h2>

            <p>{action.description}</p>
          </button>
        ))}
      </div>
    </section>
  );
}
