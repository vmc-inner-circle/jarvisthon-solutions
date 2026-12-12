export default function ProjectCard(props: { title?: string }) {
  return <div className="projectcard">{props.title ?? 'ProjectCard'}</div>;
}
