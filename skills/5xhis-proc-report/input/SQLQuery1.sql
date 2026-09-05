

SELECT g.PRIMARYDOC, count(*) as NUM
from 
  (
  SELECT
    n.REGOPTID,
    n.OPERADATE,
    LEFT(m.NEW_VALUE, CHARINDEX(',', m.NEW_VALUE + ',') - 1) AS PRIMARYDOC
  FROM
    [188.188.10.76].ACIS.dbo.TH_BUSI_OPERATION_INFO n WITH (NOLOCK)
    INNER JOIN (
      SELECT
        t.REGOPTID,
        t.NEW_VALUE
      FROM
        (
          SELECT
            a.REGOPTID,
            a.NEW_VALUE,
            a.OPERATOR_TIME,
            -- 按 REGOPTID 分组，按 OPERATOR_TIME 倒序，最新的排第1
            ROW_NUMBER () OVER (PARTITION BY a.REGOPTID ORDER BY a.OPERATOR_TIME DESC) AS rn
          FROM
            [188.188.10.76].ACIS.dbo.TH_BUSI_DOC_HISTORY_RECORD a WITH (NOLOCK)
          WHERE
            (a.DEL_FLAG = 0 OR a.DEL_FLAG IS NULL)
            AND a.DOC_TYPE = '1'
            AND a.FIELD_CODE = 'primaryDocList'
        ) t
        -- 只取每个 REGOPTID 最新的 1 条
      WHERE
        t.rn = 1
    ) m ON n.REGOPTID = m.REGOPTID
  )  g
  where g.OPERADATE > '2026-01-01'  and g.OPERADATE < '2026-02-01'
GROUP BY g.PRIMARYDOC