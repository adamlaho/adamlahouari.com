import type { NewPaper, PaperPost } from '@/lib/papers';
import { Ext } from '@/components/ui';

/** The text of one daily post, with its links. */
export function PostText({ post, papers }: { post: PaperPost; papers: NewPaper[] }) {
  return (
    <div className="reading">
      {post.parts.map((part, i) => (
        <p key={i}>
          {part.map((x, k) => {
            if (typeof x === 'string') return x;
            const paper = papers.find((p) => p.id === x.paper);
            return paper && <Ext key={k} href={paper.url}>{paper.title}</Ext>;
          })}
        </p>
      ))}
    </div>
  );
}
