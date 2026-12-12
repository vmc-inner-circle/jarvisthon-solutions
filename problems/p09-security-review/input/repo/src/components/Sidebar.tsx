export default function Sidebar(props: { title?: string }) {
  return <div className="sidebar">{props.title ?? 'Sidebar'}</div>;
}
