-- bucket: mod(crc32(to_utf8(node)), 256) 256
-- one row per node holding every section of its page as JSON. the server reads one small file and returns the column the tab asks for.
select n.id node, th.themes, mo.momentum, pr.problems, pe.people, co.said, co.venues, co.papers conf_papers, aw.awards, ve.journals, ve.universities,
       nm.by_year money_by_year, nm.n_by_year awards_by_year, nm.types money_types, nm.funders
from academia.ref_nodes n left join academia.v2_node_theme th on th.node = n.id left join academia.v2_node_momentum mo on mo.node = n.id left join academia.v2_node_problems pr on pr.node = n.id
left join academia.v2_node_people pe on pe.node = n.id left join academia.v2_node_conf co on co.node = n.id left join academia.v2_node_award aw on aw.node = n.id
left join academia.v2_node_venue ve on ve.node = n.id left join academia.v2_node_money nm on nm.node = n.id
