export default function AdminPanel(props: { title?: string }) {
  return <div className="adminpanel">{props.title ?? 'AdminPanel'}</div>;
}
