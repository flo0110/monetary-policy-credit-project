"""Offline checks of the financially material sign and timing conventions."""
import tempfile
import unittest
from pathlib import Path

import numpy as np
import pandas as pd

from prepare_data import align, classify, read_events


class PipelineTests(unittest.TestCase):
    def test_all_quadrants_and_unclassified_inputs(self):
        events=classify(pd.DataFrame({'yield_change':[-1,-1,1,1,0,np.nan,-1],
                                     'equity_change':[1,-1,1,-1,1,1,np.nan]}))
        self.assertEqual(events.shock_type.tolist(), ['monetary_accommodation','negative_information',
            'positive_information','monetary_tightening','unclassified','unclassified','unclassified'])
        self.assertEqual(events.signal.tolist(), [1,-1,1,-1,0,0,0])

    def test_weekend_entry_pre_event_controls_and_incomplete_horizons(self):
        dates=pd.to_datetime(['2026-03-13','2026-03-16','2026-03-17','2026-03-18','2026-03-19','2026-03-20'])
        market=pd.DataFrame({'HYG_open':[100]*6,'HYG_price':[101,102,103,104,105,106],
                             'IEI_open':[50]*6,'IEI_price':[50,51,52,53,54,55],
                             'VIX_lag2':[10,20,30,40,50,60]}, index=dates)
        events=classify(pd.DataFrame({'event_date':pd.to_datetime(['2026-03-13','2026-03-15','2026-03-20']),
                                     'yield_change':[-1,-1,1],'equity_change':[1,-1,1]}))
        panel=align(events,market)
        self.assertEqual(panel.entry_date.iloc[0],pd.Timestamp('2026-03-16'))
        self.assertEqual(panel.entry_date.iloc[1],pd.Timestamp('2026-03-16'))
        self.assertAlmostEqual(panel.HYG_fwd_1d.iloc[1],.02)
        self.assertAlmostEqual(panel.HYG_fwd_5d.iloc[1],.06)
        self.assertEqual(panel.VIX_lag2.iloc[1],10)
        self.assertTrue(pd.isna(panel.VIX_lag2.iloc[0]))
        self.assertTrue(pd.isna(panel.HYG_fwd_1d.iloc[2]))
        self.assertEqual(panel.eligible_5d.tolist(),[True,True,False])

    def test_workbook_header_units_and_metadata_retention(self):
        frame=pd.DataFrame({'Date':pd.to_datetime(['2025-01-29']), 'UST2Y':[-.02],
                            'SP500':[.50], 'Unscheduled':[0], 'PC':[1], 'SEP':[0]})
        with tempfile.TemporaryDirectory() as folder:
            path=Path(folder)/'source.xlsx'
            with pd.ExcelWriter(path) as writer:
                frame.to_excel(writer,sheet_name='Monetary Events',index=False,startrow=2)
            result=read_events(path,'Monetary Events','2010-01-01','2026-12-09')
        self.assertAlmostEqual(result.yield_change.iloc[0],-.02)
        self.assertAlmostEqual(result.equity_change.iloc[0],.50)
        self.assertEqual(result.source_pc.iloc[0],1)
        self.assertEqual(result.shock_type.iloc[0],'monetary_accommodation')


if __name__=='__main__':
    unittest.main()
