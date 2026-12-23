import Link from 'next/link';
import { PageHeader } from '@/components/ui';

export default function NotFound() {
  return (
    <PageHeader title="This page does not exist" lead="The address may have changed when the site was rebuilt.">
      <div className="flex flex-wrap gap-3">
        <Link href="/publications" className="btn btn-primary">See publications</Link>
        <Link href="/" className="btn">Go to the home page</Link>
      </div>
    </PageHeader>
  );
}
