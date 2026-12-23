import { OG_SIZE, ogImage } from '@/lib/og';

export const size = OG_SIZE;
export const contentType = 'image/png';
export const alt = 'Adam Lahouari, over a map of 65 crystal unit cells coloured by energy';

export default function Image() {
  return ogImage('Adam Lahouari', 'Machine-learned potentials for crystals, surfaces and reactions');
}
