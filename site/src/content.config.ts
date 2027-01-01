import { defineCollection } from 'astro:content';
import { glob } from 'astro/loaders';
import { z } from 'astro/zod';
import { DOCS } from './lib/paths.mjs';

const person = z.object({ good: z.string(), fix: z.string() }).strict();
const folder = ({ entry }: { entry: string }) => entry.split('/')[0];
const name = ({ entry }: { entry: string }) => entry.replace(/\.md$/, '');

// 一场的复盘。开头这些字段每场都一样，缺一项、多一项、账号写错都不发布。写法见 templates/review.md
const reviews = defineCollection({
  loader: glob({ base: '../vp', pattern: '*/review.md', generateId: folder }),
  schema: z
    .object({
      title: z.string().max(60),
      sub: z.string().optional(),
      last_time: z.string().optional(),
      keep: z.string(),
      regret: z.string(),
      next: z
        .array(
          z
            .object({
              when: z.string(),
              who: z.string(),
              do: z.string(),
              check: z.string(),
              from: z.array(z.number().int()).min(1),
            })
            .strict(),
        )
        .min(1)
        .max(3),
      people: z.object({ Lucius7: person, xiandehuangyu: person, kingofscout: person }).strict(),
    })
    .strict(),
});

// 没过的题的分层提示。和复盘是两种读法，单独一页：补题时一层一层点开看
const hints = defineCollection({
  loader: glob({ base: '../vp', pattern: '*/hints.md', generateId: folder }),
});

// 前六场写的长复盘和题解，从 tex 转过来，文字没有动
const long = defineCollection({
  loader: glob({ base: '../vp', pattern: '*/{long,solutions}.md', generateId: name }),
});

// 三个人的训练情况。开头四句放在页头，upto 是写到了哪一场；下面每一节排到对应的数据旁边
const people = defineCollection({
  loader: glob({
    base: '../training',
    pattern: '{lucius7,xiandehuangyu,kingofscout}.md',
    generateId: name,
  }),
  schema: z
    .object({
      title: z.string().max(40),
      role: z.string(),
      good: z.string(),
      fix: z.string(),
      upto: z.string().regex(/^\d\d-\d\d$/, 'upto 写成 12-27 这样'),
    })
    .strict(),
});

// 守则、流程、题单这些说明：仓库里的 Markdown 直接用，不另写一份
const docs = defineCollection({
  loader: glob({ base: '..', pattern: DOCS, generateId: ({ entry }) => entry }),
});

export const collections = { reviews, hints, long, people, docs };
