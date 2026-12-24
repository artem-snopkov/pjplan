from datetime import datetime
from unittest import TestCase

import pjplan as pl
from pjplan import Task, WBS


class TestForwardScheduler(TestCase):

    def test_calc_1(self):
        p = WBS()
        with p // Task(1, "1") as first:
            with first // Task(2, "2", start=datetime.now(), end=datetime(2022, 11, 1)) as second:
                second // Task(3, "3", start=datetime(2022, 11, 1), end=datetime(2022, 12, 1), resource='Test')

        s = pl.ForwardScheduler(start=datetime(2022, 1, 1)).calc(p).schedule

        self.assertEqual(p[3].start, s[2].start)
        self.assertEqual(p[3].start, s[1].start)
        self.assertEqual(p[3].end, s[2].end)
        self.assertEqual(p[3].end, s[1].end)

    def test_calc_2(self):
        """
        В WBS две задачи на одного исполнителя.
        При расчете расписания сначала выполняется первая задача, затем вторая
        """
        p = WBS()
        p // Task(1, estimate=10, resource='default')
        p // Task(2, estimate=16, resource='default')

        s = pl.ForwardScheduler(start=datetime(2026, 1, 1), now=datetime(2026, 1, 1)).calc(p).schedule

        self.assertEqual(datetime(2026, 1, 1), s[1].start)
        self.assertEqual(datetime(2026, 1, 2, 6), s[1].end)
        self.assertEqual(datetime(2026, 1, 2, 6), s[2].start)
        self.assertEqual(datetime(2026, 1, 6, 6), s[2].end)

    def test_calc_3(self):
        """
        В WBS две задачи. У второй есть дата начала, у первой - нет.
        Исполнение второй прерывается на время, пока делается первая задача
        """
        p = WBS()
        p // Task(1, estimate=8, resource='default')
        p // Task(2, start=datetime(2026, 1, 1), estimate=8, resource='default')

        s = pl.ForwardScheduler(start=datetime(2026, 1, 1), now=datetime(2026, 1, 1)).calc(p).schedule

        self.assertEqual(datetime(2026, 1, 1), s[1].start)
        self.assertEqual(datetime(2026, 1, 2), s[1].end)
        self.assertEqual(datetime(2026, 1, 1), s[2].start)
        self.assertEqual(datetime(2026, 1, 3), s[2].end)

    def test_calc_4(self):
        p = WBS()
        p // Task(1, estimate=8, resource='default')
        p[1] >> p // Task(2, 'ms', milestone=True)

        s = pl.ForwardScheduler(start=datetime(2026, 1, 1), now=datetime(2026, 1, 1)).calc(p).schedule

        self.assertEqual(datetime(2026, 1, 2), s[1].end)
        self.assertEqual(datetime(2026, 1, 2), s[2].start)

    # noinspection PyStatementEffect
    def test_calc_5(self):
        p = WBS()
        p // Task(1, estimate=8, resource='default')
        p // Task(2, estimate=8)

        p[2] >> p[1]

        s = pl.ForwardScheduler(start=datetime(2026, 1, 1), now=datetime(2026, 1, 1)).calc(p).schedule

        self.assertEqual(datetime(2026, 1, 1), s[2].start)
        self.assertEqual(datetime(2026, 1, 2), s[1].start)

    def test_calc_6(self):
        """Если start не задан, точка отсчёта берётся из now"""
        p = WBS()
        p // Task(1, estimate=10, resource='default')
        p // Task(2, estimate=16, resource='default')

        s = pl.ForwardScheduler(now=datetime(2026, 1, 1)).calc(p).schedule

        self.assertEqual(datetime(2026, 1, 1), s[1].start)
        self.assertEqual(datetime(2026, 1, 2, 6), s[1].end)
        self.assertEqual(datetime(2026, 1, 6, 6), s[2].end)


class TestBackwardScheduler(TestCase):

    def test_calc_1(self):
        """Задача занимает последний рабочий день перед end"""
        p = WBS()
        p // Task(1, estimate=8, resource='default')

        s = pl.BackwardScheduler(end=datetime(2026, 1, 9)).calc(p).schedule

        self.assertEqual(datetime(2026, 1, 8), s[1].start)
        self.assertEqual(datetime(2026, 1, 9), s[1].end)

    def test_calc_2(self):
        """
        В WBS две задачи на одного исполнителя.
        Они ставятся в обратном порядке: последняя в WBS задача заканчивается в end
        """
        p = WBS()
        p // Task(1, estimate=8, resource='default')
        p // Task(2, estimate=16, resource='default')

        s = pl.BackwardScheduler(end=datetime(2026, 1, 9)).calc(p).schedule

        self.assertEqual(datetime(2026, 1, 6), s[1].start)
        self.assertEqual(datetime(2026, 1, 7), s[1].end)
        self.assertEqual(datetime(2026, 1, 7), s[2].start)
        self.assertEqual(datetime(2026, 1, 9), s[2].end)

    def test_calc_3(self):
        """Если end не задан, он берётся из now"""
        p = WBS()
        p // Task(1, estimate=8, resource='default')
        p // Task(2, estimate=16, resource='default')

        s = pl.BackwardScheduler(now=datetime(2026, 1, 9)).calc(p).schedule

        self.assertEqual(datetime(2026, 1, 6), s[1].start)
        self.assertEqual(datetime(2026, 1, 9), s[2].end)
