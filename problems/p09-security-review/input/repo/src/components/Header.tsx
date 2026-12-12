export default function Header(props: { title?: string }) {
  return <div className="header">{props.title ?? 'Header'}</div>;
}
