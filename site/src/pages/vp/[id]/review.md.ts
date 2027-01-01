// “导出 Markdown”下载的文件，就是仓库里的那份
import { contests, reviewed } from '../../../lib/data';
import { readReview } from '../../../lib/review';

export const getStaticPaths = () => contests.filter((c) => reviewed(c.id)).map((c) => ({ params: { id: c.id } }));
export const GET = ({ params }: { params: { id: string } }) => new Response(readReview(params.id).source);
